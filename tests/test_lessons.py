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
