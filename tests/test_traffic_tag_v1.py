import unittest, importlib.util
from pathlib import Path
root=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("installer",root/"scripts/install_traffic_tag.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
class Tests(unittest.TestCase):
    def test_two_tenants(self):
        html=(root/"index.html").read_text(encoding="utf-8")
        for mid in ["G-TEST123456","G-OTHER12345"]:
            result=m.install(html,mid)
            self.assertEqual(result.split("</head>",1)[1],html.split("</head>",1)[1])
            self.assertIn(mid,result)
            self.assertEqual(result.count("ONLY_ONE_TRAFFIC_V1"),1)
            with self.assertRaises(ValueError): m.install(result,mid)
    def test_invalid(self):
        with self.assertRaises(ValueError): m.install("<head></head>","invalid")
    def test_existing(self):
        with self.assertRaises(ValueError): m.install("<head>googletagmanager.com/gtag/js</head>","G-TEST123456")
if __name__=="__main__": unittest.main()
