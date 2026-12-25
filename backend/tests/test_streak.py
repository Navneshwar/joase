from types import SimpleNamespace
from joase_api import memory
from joase_api.db import Store


def test_beaten_once_after_five_distinct_clean_solves(tmp_path):
    catalog = SimpleNamespace(problems={str(i):{"mistakes":["wrong_start"]} for i in range(7)})
    with Store(tmp_path).connect() as db:
        def record(pid,passed):
            label = None if passed else "wrong_start"
            db.execute("""INSERT INTO attempts(problem,topic,title,at,day,code,diff,mode,passed,help,label,ms,qualified)
                VALUES(?,'arrays','','','','','','submit',?,0,?,1,?)""",(pid,passed,label,passed))
            return memory.beaten(db,catalog,pid)
        record("0",False)
        assert record("0",True)==[]
        for i in range(1,5):
            assert record(str(i),True)==[]
        assert record("5",True)==["wrong_start"]
        assert record("5",True)==[]

