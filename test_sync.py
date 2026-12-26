import unittest
from sync import clean, render, extract, json, Path

class Checks(unittest.TestCase):
    def setUp(self):
        self.items = json.loads(Path('catalog.json').read_text())

    def test_order(self):
        self.assertEqual(clean(self.items[::-1]), self.items)

    def test_invalid(self):
        for key, value in [('url','javascript:alert(1)'), ('slug','../private'), ('about','')]:
            with self.assertRaises(ValueError):
                clean([{**self.items[0], key:value}])
        for rows in [[], self.items*2]:
            with self.assertRaises(ValueError):
                clean(rows)

    def test_public(self):
        data = json.dumps({'products':self.items})
        page = 'self.__next_f.push([1,'+json.dumps(data)+'])</script>'
        self.assertEqual(clean(extract(page)), self.items)
        for item in self.items:
            self.assertIn(item['profile'], render(self.items))

    def test_escape(self):
        self.assertNotIn('<script>',render([{**self.items[0],'about':'<script>'}]))
