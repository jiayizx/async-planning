"""One bounded local temporal-planner call with complete diagnostic capture.

This adapter never rescales or repairs a returned schedule. It does not receive
gold data, and passes the input PDDL verbatim to the configured executable.
"""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
import subprocess
import time

from src.method.pddl_solver import PARSER_VERSION, _parse_plan


def solve_local(binary: Path, domain: str, problem: str, output_dir: Path,
                *, timeout: float = 10.0) -> dict:
    output_dir.mkdir(parents=True, exist_ok=True)
    domain_path, problem_path = output_dir / 'domain.pddl', output_dir / 'problem.pddl'
    domain_path.write_text(domain)
    problem_path.write_text(problem)
    command = [str(binary.resolve()), str(domain_path.resolve()), str(problem_path.resolve())]
    env = {**os.environ, 'OMP_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1'}
    start = time.monotonic()
    try:
        proc = subprocess.run(command, capture_output=True, timeout=timeout, env=env)
        stdout, stderr = proc.stdout, proc.stderr
        returncode, timed_out, launch_error = proc.returncode, False, None
    except subprocess.TimeoutExpired as exc:
        stdout, stderr = exc.stdout or b'', exc.stderr or b''
        returncode, timed_out, launch_error = None, True, None
    except OSError as exc:
        stdout, stderr = b'', str(exc).encode()
        returncode, timed_out, launch_error = None, False, type(exc).__name__
    elapsed = time.monotonic() - start
    (output_dir / 'stdout.txt').write_bytes(stdout)
    (output_dir / 'stderr.txt').write_bytes(stderr)
    parsed = _parse_plan(stdout.decode(errors='replace'))
    if launch_error:
        status = 'launch_error'
    elif timed_out:
        status = 'timeout'
    elif returncode != 0:
        status = 'nonzero_exit'
    elif parsed is None:
        status = 'empty_stdout' if not stdout.strip() else 'no_parseable_plan'
    elif parsed.error:
        status = 'invalid_numeric_output'
    elif not parsed.plan:
        status = 'empty_plan'
    else:
        status = 'plan_returned'
    return {
        'status': status, 'returncode': returncode, 'timed_out': timed_out,
        'launch_error': launch_error, 'elapsed_seconds': elapsed,
        'timeout_seconds': timeout, 'parser_version': PARSER_VERSION,
        'parser_error': parsed.error if parsed else None,
        'plan': parsed.plan if parsed else [],
        'makespan_seconds': parsed.makespan_seconds if parsed else None,
        'reported_metric': parsed.reported_metric if parsed else None,
        'overflow_marker': b'-2147483.00-647' in stdout,
        'input_sha256': hashlib.sha256((domain + '\0' + problem).encode()).hexdigest(),
        'stdout_sha256': hashlib.sha256(stdout).hexdigest(),
        'stderr_sha256': hashlib.sha256(stderr).hexdigest(),
    }
