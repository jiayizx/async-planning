# Frozen IR replay with local OPTIC

This artifact compares unpatched and patched builds of the same OPTIC source on
250 unique Gold IR tasks and all 1,000 archived NL IR records. Both conditions use
original seconds, an explicit makespan objective, a 10-second wall-clock limit,
one solver call per available IR, and the unchanged common gold schedule validator.
There are no model or remote-solver API calls, time rescaling, grid rounding, or
schedule repairs. The 46 records without usable NL IR remain failures.

## Source and patch

- Upstream: <https://github.com/KavrakiLab/optic>
- Commit: `b8f8d9e48620d2b27311e3fbaafdbcb5defe9b15`
- `optic-upstream-source.tar.gz`: source at that commit, including its license.
- `optic-time-output-int64.patch`: the only source change between the builds.
- `build_manifest.json`: source, patch, binary and dependency SHA256 values.
- `compile_commands.json`: actual compiler invocation for this build.

`Planner::threeDP` formerly stored milliseconds in a 32-bit `int`, which overflows
above approximately 2,147,483.647 seconds. The patch changes this local variable to
`std::int64_t`. Search, scheduling, objective, timestamp values and output precision
are otherwise unchanged. Eight standalone formatting regression cases, including
the overflow boundary and billion-second values, are saved alongside the artifact.

The binaries were built for x86_64 Linux with GCC 11.4.0 and identical upstream
Release flags (including its final `-Ofast` and `-march=native`). They are preserved
for auditing; rebuilding from source is preferable on other CPUs. Runtime COIN-OR,
BLAS/LAPACK and Fortran libraries are in `lib/`; system glibc/libstdc++ are required.
The downloaded Ubuntu dependency package names and hashes are in the manifest.

With the upstream CMake/Flex/Bison/COIN-OR/GSL dependencies installed, build the
upstream source once, preserve `build/src/optic/optic-clp`, apply the supplied patch
using `git apply`, and rebuild. Use the same compiler and flags for both builds.

## Replay

From the repository root:

```bash
LD_LIBRARY_PATH="$PWD/docs/optic_ir_replay_2026-09-19/lib" \
venv/bin/python scripts/replay_common_ir_local.py \
  --unpatched docs/optic_ir_replay_2026-09-19/bin/optic-clp-unpatched \
  --patched docs/optic_ir_replay_2026-09-19/bin/optic-clp-patched \
  --workers 3 --timeout 10
```

The script resumes existing per-record results after checking their input metadata,
binary checksum, timeout and output hashes. For fresh solver calls, pass a new
`--out` directory **inside this repository**. Gold/NL inputs are loaded from the
original archives, independently checked against their paired CP-SAT inputs, and
never regenerated. The compiler reproduces every available archived PDDL exactly
when its explicit-metric option is disabled; both new conditions enable that option.

`summary.json` contains all counts and verdicts. Per-record directories preserve
the input IR, exact PDDL, stdout, stderr, return code, timing and failure category.
Timeouts and nonzero exits count as failures, with partial output retained. Returned
plans are checked against the original gold task. A separate input-IR diagnostic
helps distinguish an erroneous extracted graph from an invalid solver schedule;
it never changes inputs or output schedules.

`smoke/` holds two preliminary solver runs on one large-duration task; the reported
paired experiment contains 2,408 solver calls, excluding these two checks. The
1,000 historical Gold IR runs are four repeated executions of the same 250 inputs;
their old scores are preserved separately and not relabeled as results of the new
local build. The old remote service binary version is unavailable.
