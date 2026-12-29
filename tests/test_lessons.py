import unittest
from understand.scripts.center import topics, validate_lesson, encode


class Teaching(unittest.TestCase):
    def test_version_and_privacy(self):
        def item(value):
            return dict(key="fee", name="运费", cases=[["正常","输入",value,"说明","验证"],["例外","输入","另一个结果","说明","未核"]])
        rows = [dict(id="a",lesson=item("新")),dict(id="b",lesson=item("旧")),
                dict(id="c",lesson=item("旧")),dict(id="d"),dict(id="e",client="page-design",lesson=item("提案"))]
        result=topics(rows,{})
        self.assertEqual(len(result),1)
        self.assertEqual([v["id"] for v in result[0]["versions"]],["a","b"])
        self.assertEqual(topics(rows,{"a":None,"b":None,"c":None}),[])
        self.assertFalse("<" in encode(item("</script>")))
        self.assertEqual(topics([rows[3]],{"d":item("回填")})[0]["key"],"fee")

    def test_require_boundary(self):
        for value in (True,{},dict(key="bad space",name="a",cases=[]),
                      dict(key="fee",name="a",cases=[["v"]*5]*2)):
            with self.assertRaises(ValueError):
                validate_lesson(value)

    def test_animation_validation(self):
        track=dict(kind="flow", labels=["stock","order"],
                   frames=[["start","idle","9","3"],["end","ok","6","3"]])
        item=dict(key="stock",name="stock",cases=[["a"]*5,["b"]*5],animations=[track,track])
        validate_lesson(item)
        for defect in [dict(actions=[["play",2,0]]), dict(kind="script"),
                       dict(frames=[track["frames"][0]]*2),dict(labels=["x","y","z"])]:
            with self.assertRaises(ValueError):
                validate_lesson(dict(item,animations=[track,dict(track,**defect)]))
        old={k:v for k,v in item.items() if k!="animations"}
        validate_lesson(old)
        self.assertEqual(len(topics([dict(id="new",lesson=item),dict(id="old",lesson=old)],{})[0]["versions"]),2)

    def test_director_focus_and_auto(self):
        track=dict(kind="auto",labels=["start","end"],focus=1,
                   frames=[["read","idle","0","0"],["count","ok","1","2"]])
        item=dict(key="totals",name="totals",cases=[["a"]*5,["b"]*5],animations=[track,track])
        validate_lesson(item)
        for value in (-1,2,True,"0"):
            with self.assertRaises(ValueError):
                validate_lesson(dict(item,animations=[track,dict(track,focus=value)]))
