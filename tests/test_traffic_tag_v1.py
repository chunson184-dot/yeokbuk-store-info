import unittest, importlib.util
from pathlib import Path
root=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("installer",root/"scripts/install_traffic_tag.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
class Tests(unittest.TestCase):
    def test_two_tenants(self):
        html="<html><head><title>Tenant fixture</title></head><body><a href=\"tel:123\">Call</a></body></html>"
        for mid in ["G-TEST123456","G-OTHER12345"]:
            result=m.install(html,mid)
            self.assertEqual(result.split("</head>",1)[1],html.split("</head>",1)[1])
            self.assertIn(mid,result)
            self.assertEqual(result.count("ONLY_ONE_TRAFFIC_V1"),1)
            with self.assertRaises(ValueError): m.install(result,mid)
    def test_staged_homepage(self):
        html=(root/"index.html").read_text(encoding="utf-8")
        mid="G-TPTFL7XV24"
        self.assertEqual(html.count("ONLY_ONE_TRAFFIC_V1"),1)
        self.assertEqual(html.count("googletagmanager.com/gtag/js"),1)
        self.assertIn("var mid='"+mid+"'",html)
        self.assertIn("if(read()==='yes')start();",html)
        self.assertIn("분석 거부",html)
        self.assertNotIn('<script async src="https://www.googletagmanager.com',html)
        start=html.index("<!-- ONLY_ONE_TRAFFIC_V1 -->")
        end=html.index("</head>",start)
        original=html[:start]+html[end:]
        self.assertEqual(m.install(original,mid),html)
        with self.assertRaises(ValueError): m.install(html,mid)
    def test_invalid(self):
        with self.assertRaises(ValueError): m.install("<head></head>","invalid")
    def test_existing(self):
        with self.assertRaises(ValueError): m.install("<head>googletagmanager.com/gtag/js</head>","G-TEST123456")
if __name__=="__main__": unittest.main()
