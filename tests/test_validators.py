import unittest
from utils.validators import valid_url,valid_code,clean
class ValidatorTests(unittest.TestCase):
 def test_url(self): self.assertEqual(valid_url('https://example.com'),'https://example.com')
 def test_bad_url(self):
  with self.assertRaises(ValueError): valid_url('javascript:alert(1)')
 def test_code(self): self.assertEqual(valid_code('mason_25'),'MASON_25')
 def test_bad_code(self):
  with self.assertRaises(ValueError): valid_code('промо')
 def test_clean(self): self.assertEqual(clean('  hello   world '),'hello world')
if __name__=='__main__': unittest.main()

