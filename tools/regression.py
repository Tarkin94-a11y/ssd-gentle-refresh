from pathlib import Path
import unittest, sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
sys.path.insert(0,str(root/'tests'))
loader=unittest.TestLoader()
suite=unittest.TestSuite(loader.loadTestsFromName(p.stem) for p in sorted((root/'tests').glob('test_*.py')) if p.name!='test_ui_100.py')
sys.exit(not unittest.TextTestRunner().run(suite).wasSuccessful())
