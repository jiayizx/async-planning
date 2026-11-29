import copy
import unittest

from src.evaluation.planner_schedule import grade_plan
from src.evaluation.task_graph import evaluate_schedule, map_solver_plan
from src.evaluation.pddl_structure import project_pddl, recover_step_actions


GOLD = {"durations": [10,10,10], "edges": [[0,1],[1,2]], "step_to_node": {"1":0,"2":1,"3":2}}
GRAPH = {"actions": [{"id":f"step{i}","duration":10} for i in [1,2,3]],
         "dependencies": [["step1","step2"],["step2","step3"]]}


def pddl_record(parameterized=False):
    atom = lambda i: f"(finished step{i})" if parameterized else f"(s{i}_finished)"
    predicates = "(finished ?s - step)" if parameterized else " ".join(atom(i) for i in [1,2,3])
    actions = []
    for i in [1,2,3]:
        condition = "(and)" if i == 1 else f"(at start {atom(i-1)})"
        actions.append(f"(:durative-action step{i} :parameters () :duration (= ?duration 10) :condition {condition} :effect (at end {atom(i)}))")
    return {"domain_pddl": f"(define (domain d) (:types step) (:predicates {predicates}) {' '.join(actions)})",
            "problem_pddl": f"(define (problem p) (:domain d) (:objects step1 step2 step3 - step) (:init) (:goal {atom(3)}))"}


class ScheduleTests(unittest.TestCase):
    def test_redundant_edge_is_semantically_equal(self):
        spec = copy.deepcopy(GRAPH)
        spec["dependencies"].append(["step1","step3"])
        result = grade_plan(spec,30,GOLD)
        self.assertTrue(result["plan_correct"])
        self.assertTrue(result["graph_equivalent"])
        self.assertFalse(result["graph_exact"])

    def test_schedule_success_does_not_prove_graph_faithfulness(self):
        gold = {**GOLD,"edges":[[0,2],[1,2]]}
        spec = copy.deepcopy(GRAPH)
        spec["dependencies"] = [["step1","step3"]]
        result = grade_plan(spec,20,gold)
        self.assertTrue(result["plan_correct"])
        self.assertFalse(result["graph_equivalent"])

    def test_invalid_graphs(self):
        for change in [lambda s:s["dependencies"].append(["step3","step1"]),
                       lambda s:s["dependencies"].append(["step9","step1"]),
                       lambda s:s["actions"].append(s["actions"][0]),
                       lambda s:s["actions"][0].update(duration=float("nan")),
                       lambda s:s["actions"][0].update(duration=-10),
                       lambda s:s["actions"][0].update(duration=10.4)]:
            spec = copy.deepcopy(GRAPH); change(spec)
            self.assertFalse(grade_plan(spec,30,GOLD)["plan_correct"])

    def test_same_schedule_same_judgment(self):
        schedule = [(0,"step1",10),(10.001,"step2",10),(20.002,"step3",10)]
        mapped = map_solver_plan(schedule,["step1","step2","step3"])
        self.assertTrue(evaluate_schedule(mapped,GOLD,30)["success"])
        self.assertFalse(evaluate_schedule(mapped+[(40,1,10)],GOLD,30)["success"])
        self.assertFalse(evaluate_schedule([(-1,1,10),(10,2,10),(20,3,10)],GOLD,30)["success"])
        # A repeated schema on a different object is still a repeated action.
        repeated = map_solver_plan([(0,"step1 step1",10),(10,"step1 step2",10),(20,"step3 step3",10)],["step1","step2","step3"])
        self.assertFalse(evaluate_schedule(repeated,GOLD,30)["success"])
        from src.evaluation.plan_validity import check_plan_validity
        self.assertTrue(check_plan_validity(schedule,GOLD,step_actions=['step1','step2','step3'])[0])
        self.assertFalse(check_plan_validity(schedule+[schedule[0]],GOLD,step_actions=['step1','step2','step3'])[0])


class PDDLTests(unittest.TestCase):
    def test_renaming_and_parameterized_atoms(self):
        for parameterized in [False,True]:
            record = pddl_record(parameterized)
            a = project_pddl(record,3)
            renamed = {k:v.replace("finished","complete") for k,v in record.items()}
            b = project_pddl(renamed,3)
            self.assertEqual(a["edges"],{(1,2),(2,3)})
            self.assertEqual(a["goal_steps"],{1,2,3})
            self.assertEqual(a,b)

    def test_unknown_is_not_missing_goal(self):
        record = pddl_record(True)
        record["domain_pddl"] = record["domain_pddl"].replace("(at end (finished step1))", "(at end (finished step3))")
        result = project_pddl(record,3)
        self.assertIsNone(result["goal_steps"])
        self.assertIn("ambiguous",result["goal_status"])

    def test_syntax_and_unsupported_are_explicit(self):
        record = pddl_record()
        record["domain_pddl"] += ")"
        self.assertEqual(project_pddl(record,3)["parse_status"],"unbalanced_pddl")
        record = pddl_record()
        record["problem_pddl"] = record["problem_pddl"].replace("(:goal (s3_finished))","(:goal (or (s2_finished) (s3_finished)))")
        self.assertIn("unsupported",project_pddl(record,3)["goal_status"])

    def test_mapping_must_match_saved_pddl(self):
        record = pddl_record()
        import json
        mapping = ["step1","step2","step3"]
        for wrap in [lambda d:d,lambda d:{"responses":d},lambda d:{"responses":[d]}]:
            candidate = {**record,"step_actions":mapping}
            record["llm_response"] = json.dumps(wrap(candidate))
            self.assertEqual(recover_step_actions(record,3),(mapping,"saved_mapping"))
        record["chat_history"] = [{"role":"assistant","content":json.dumps({"domain_pddl":"different","problem_pddl":"different","step_actions":list(reversed(mapping))})}]
        self.assertEqual(recover_step_actions(record,3)[0],mapping)

    def test_explanatory_mapping_and_singleton_types(self):
        import json
        record=pddl_record()
        payload={**record,'step_actions':[f'Step {i}: step{i} (10 seconds)' for i in [1,2,3]]+['Total time: 30 seconds.']}
        record['llm_response']=json.dumps(payload)
        self.assertEqual(recover_step_actions(record,3),(['step1','step2','step3'],'saved_mapping'))
        record={'domain_pddl':'(define (domain d) (:types unit) (:predicates (done ?x - unit)) (:durative-action prepare :parameters (?x - unit) :duration (= ?duration 10) :condition (and) :effect (at end (done ?x))))',
                'problem_pddl':'(define (problem p) (:domain d) (:objects step1 - unit) (:init) (:goal (done step1)))'}
        self.assertEqual(recover_step_actions(record,1),(['prepare'],'explicit_schema_bindings'))

    def test_static_binding_is_unique_and_name_invariant(self):
        record={'domain_pddl':'(define (domain d) (:types step) (:predicates (tag ?s - step) (done ?s - step)) (:durative-action prepare :parameters (?s - step) :duration (= ?duration 10) :condition (at start (tag ?s)) :effect (at end (done ?s))))',
                'problem_pddl':'(define (problem p) (:domain d) (:objects step1 unused - step) (:init (tag step1)) (:goal (done step1)))'}
        self.assertEqual(recover_step_actions(record,1),(['prepare'],'explicit_schema_bindings'))
        renamed={k:v.replace('tag','unrelated_name') for k,v in record.items()}
        self.assertEqual(recover_step_actions(renamed,1),(['prepare'],'explicit_schema_bindings'))
        record['problem_pddl']=record['problem_pddl'].replace('(:init (tag step1))','(:init (tag step1) (tag unused))')
        self.assertIsNone(recover_step_actions(record,1)[0])


class OnlineTests(unittest.TestCase):
    def episode(self,when=5,deadline=None):
        delta={'add_items':{'b':{'state':'raw'}},'add_deliveries':[{'id':'new','required_states':{'b':'cut'}}]}
        if deadline is not None:
            delta['set_deadline']=deadline
        return {'initial_task':{'items':{'a':{'state':'raw'}},'stations':{'cutting_board':1},
                                'action_durations':{'cut':3},'deliveries':[{'id':'old','required_states':{'a':'cut'}}]},
                'events':[{'id':'event','trigger_time':when,'delta':delta}]}

    def test_arrival_time_and_duration(self):
        from src.evaluation.online_truth import replay_true_episode
        from src.envs.robo_async.engine import PlanStep
        good=[PlanStep(0,3,'cut',['a']),PlanStep(5,3,'cut',['b'])]
        self.assertTrue(replay_true_episode(self.episode(),good)['feasible'])
        early=[PlanStep(0,3,'cut',['a']),PlanStep(3,3,'cut',['b'])]
        self.assertFalse(replay_true_episode(self.episode(),early)['feasible'])
        wrong=[PlanStep(0,2,'cut',['a']),PlanStep(5,3,'cut',['b'])]
        self.assertEqual(replay_true_episode(self.episode(),wrong)['error'],'duration mismatch')

    def test_true_deadline_and_ongoing_state(self):
        from src.evaluation.online_truth import replay_true_episode
        from src.envs.robo_async.engine import PlanStep
        steps=[PlanStep(0,3,'cut',['a']),PlanStep(3,3,'cut',['b'])]
        result=replay_true_episode(self.episode(when=1),steps)
        self.assertTrue(result['feasible'])
        self.assertEqual(result['ongoing'],[steps[0]])
        self.assertFalse(replay_true_episode(self.episode(when=1,deadline=5),steps)['feasible'])

    def test_completed_release_is_not_rounded_down(self):
        from src.envs.robo_async.engine import PlanStep
        from src.method.online_schedule import prepare_continuation, ONLINE_TIME_SCALE
        from src.method.cpsat_scheduler import solve_schedule
        spec={'actions':[{'id':'stack_a','action':'stack','item':'a','duration':1}],
              'dependencies':[{'before':'grill_a','after':'stack_a','min_lag':3}]}
        task={'items':{'a':{}},'stations':{}}
        a,d=prepare_continuation(spec,task,[PlanStep(0,10,'grill',['a'])],[],10.67)
        sr=solve_schedule(a,d,time_scale=ONLINE_TIME_SCALE)
        self.assertTrue(sr.optimal)
        self.assertAlmostEqual(10.67+sr.plan[0][0],13)
        spec['dependencies'][0]['before']='unknown_a'
        with self.assertRaisesRegex(ValueError,'unknown temporal predecessor'):
            prepare_continuation(spec,task,[],[],10.67)

    def test_ongoing_keeps_exact_resource_and_time(self):
        from src.envs.robo_async.engine import PlanStep
        from src.method.online_schedule import prepare_continuation, ONLINE_TIME_SCALE
        from src.method.cpsat_scheduler import solve_schedule
        spec={'actions':[{'id':'cut_b','action':'cut','item':'b','duration':3,'station':'cutting_board'}]}
        task={'items':{'a':{},'b':{}},'stations':{'cutting_board':1},'robots':['r1']}
        a,d=prepare_continuation(spec,task,[],[PlanStep(0,3,'cut',['r1','a'])],1.33)
        sr=solve_schedule(a,d,station_capacities=task['stations'],robots=task['robots'],time_scale=ONLINE_TIME_SCALE)
        self.assertTrue(sr.optimal)
        self.assertAlmostEqual(sr.plan[0][0]+1.33,3)

    def test_lag_can_exceed_sum_of_action_durations(self):
        from src.method.cpsat_scheduler import ScheduleAction,ScheduleDependency,solve_schedule
        sr=solve_schedule([ScheduleAction('a','task','a',1),ScheduleAction('b','task','b',1)],
                          [ScheduleDependency('a','b',10)])
        self.assertTrue(sr.optimal)
        self.assertEqual(sr.makespan,12)

    def test_empty_subset_is_proven_and_ongoing_must_finish(self):
        from src.envs.robo_async.engine import PlanStep
        from src.experiments.robo_async.run_online_planner import _continuation_oracle
        snap={'items':{'a':{'state':'raw'}},'stations':{'cutting_board':1},'action_durations':{'cut':3},
              'deliveries':[],'candidate_goals':[{'id':'a','item':'a','state':'cut','reward':5,'cost':{}}],
              'deadline':2,'inventory_limits':{},'committed_reward':0}
        oracle=_continuation_oracle(snap,[],1)
        self.assertEqual(oracle['continuation_oracle_status'],'OPTIMAL')
        self.assertEqual(oracle['continuation_oracle_reward'],0)
        snap.update(items={'a':{'state':'cutting'}},candidate_goals=[],committed_reward=5)
        oracle=_continuation_oracle(snap,[PlanStep(0,3,'cut',['a'])],1)
        self.assertEqual(oracle['continuation_oracle_status'],'INFEASIBLE')

    def test_unproven_reward_is_not_success(self):
        from src.envs.robo_async.engine import PlanStep
        from src.experiments.robo_async.run_online_planner import evaluate_episode_plan
        task={'items':{'a':{'state':'raw'}},'stations':{'cutting_board':1},'action_durations':{'cut':3},
              'deliveries':[],'candidate_goals':[{'id':'a','item':'a','state':'cut','reward':5,'cost':{}}],
              'deadline':10,'inventory_limits':{}}
        oracle={'continuation_oracle_status':'FEASIBLE','continuation_oracle_reward':5}
        result=evaluate_episode_plan([PlanStep(0,3,'cut',['a'])],task,oracle)
        self.assertFalse(result.success)
        self.assertIn('unproven',result.error)

    def test_partially_processed_candidate_is_still_available(self):
        from src.experiments.robo_async.run_online_planner import _initial_world,_snapshot_for_replan
        task={'items':{'a':{'state':'raw','fry_requires_cut':True}},'stations':{'cutting_board':1},
              'action_durations':{'cut':3,'fry':5},'deliveries':[],
              'candidate_goals':[{'id':'a','item':'a','state':'fried','reward':5,'cost':{'oil':1}}],
              'deadline':20,'inventory_limits':{'oil':1}}
        state=_initial_world(task);state.item_state['a']='cut'
        snap=_snapshot_for_replan(task,state,3)
        self.assertEqual(len(snap['candidate_goals']),1)
        self.assertEqual(snap['candidate_goals'][0]['cost'],{})
        self.assertEqual(snap['inventory_limits']['oil'],0)


if __name__ == "__main__":
    unittest.main()
