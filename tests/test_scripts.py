import sys
import os
import unittest
import tempfile
import shutil
import json
import csv
import sqlite3
import hashlib
import zipfile
import re

# Add scripts directory to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))


def _load_function(script_name, func_name, stop_marker):
    """Helper to load a function from a script without executing top-level code."""
    ns = {}
    script_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts", script_name)
    with open(script_path) as f:
        source = f.read()
    func_source = source[:source.index(stop_marker)]
    exec(func_source, ns)
    return ns[func_name]


class TestScript14BMI(unittest.TestCase):
    """Test the BMI calculator function."""

    def _get_bmi(self):
        return _load_function("14_bmi_calculator.py", "bmi", "\nprint")

    def test_normal_weight(self):
        bmi = self._get_bmi()
        result, category = bmi(70, 1.75)
        self.assertEqual(result, 22.86)
        self.assertEqual(category, "Normal")

    def test_underweight(self):
        bmi = self._get_bmi()
        result, category = bmi(50, 1.80)
        self.assertLess(result, 18.5)
        self.assertEqual(category, "Underweight")

    def test_obese(self):
        bmi = self._get_bmi()
        result, category = bmi(120, 1.70)
        self.assertGreaterEqual(result, 30)
        self.assertEqual(category, "Obese")

    def test_overweight(self):
        bmi = self._get_bmi()
        result, category = bmi(85, 1.75)
        self.assertGreaterEqual(result, 25)
        self.assertLess(result, 30)
        self.assertEqual(category, "Overweight")


class TestScript15WordCounter(unittest.TestCase):
    """Test the word counter function."""

    def _get_word_count(self):
        return _load_function("15_word_counter.py", "word_count", "\ntext")

    def test_basic_count(self):
        word_count = self._get_word_count()
        result = word_count("hello world hello")
        self.assertEqual(result["hello"], 2)
        self.assertEqual(result["world"], 1)

    def test_punctuation_stripping(self):
        word_count = self._get_word_count()
        result = word_count("hello, world! hello.")
        self.assertEqual(result["hello"], 2)
        self.assertEqual(result["world"], 1)

    def test_case_insensitive(self):
        word_count = self._get_word_count()
        result = word_count("Hello hello HELLO")
        self.assertEqual(result["hello"], 3)

    def test_empty_string(self):
        word_count = self._get_word_count()
        result = word_count("")
        self.assertEqual(result, {})


class TestScript18FileReader(unittest.TestCase):
    """Test the file reader function."""

    def _get_read_file(self):
        return _load_function("18_file_reader.py", "read_file", "\nprint")

    def test_read_existing_file(self):
        read_file = self._get_read_file()
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("test content")
            f.flush()
            name = f.name
        try:
            result = read_file(name)
            self.assertEqual(result, "test content")
        finally:
            os.unlink(name)

    def test_read_missing_file(self):
        read_file = self._get_read_file()
        result = read_file("/tmp/nonexistent_file_xyz.txt")
        self.assertEqual(result, "File not found.")


class TestScript19FileWriter(unittest.TestCase):
    """Test the file writer function."""

    def _get_write_file(self):
        return _load_function("19_file_writer.py", "write_file", "\nwrite_file(")

    def test_write_file(self):
        write_file = self._get_write_file()
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            name = f.name
        try:
            write_file(name, "hello world")
            with open(name, 'r') as f:
                self.assertEqual(f.read(), "hello world")
        finally:
            os.unlink(name)


class TestScript13PasswordGenerator(unittest.TestCase):
    """Test the password generator function."""

    def _get_generate_password(self):
        return _load_function("13_password_generator.py", "generate_password", "\nprint")

    def test_default_length(self):
        generate_password = self._get_generate_password()
        password = generate_password()
        self.assertEqual(len(password), 12)

    def test_custom_length(self):
        generate_password = self._get_generate_password()
        password = generate_password(20)
        self.assertEqual(len(password), 20)

    def test_passwords_are_different(self):
        generate_password = self._get_generate_password()
        p1 = generate_password(20)
        p2 = generate_password(20)
        self.assertNotEqual(p1, p2)


class TestScript26HashGenerator(unittest.TestCase):
    """Test the hash generator function."""

    def _get_hash_text(self):
        return _load_function("26_hash_generator.py", "hash_text", "\nprint")

    def test_sha256(self):
        hash_text = self._get_hash_text()
        result = hash_text("Hello, World!")
        expected = hashlib.sha256("Hello, World!".encode()).hexdigest()
        self.assertEqual(result, expected)

    def test_md5(self):
        hash_text = self._get_hash_text()
        result = hash_text("Hello, World!", "md5")
        expected = hashlib.md5("Hello, World!".encode()).hexdigest()
        self.assertEqual(result, expected)


class TestScript30RegexEmailFinder(unittest.TestCase):
    """Test the regex email finder function."""

    def _get_find_emails(self):
        return _load_function("30_regex_email_finder.py", "find_emails", "\ntext")

    def test_find_emails(self):
        find_emails = self._get_find_emails()
        result = find_emails("Contact us at support@example.com or sales@company.org")
        self.assertEqual(result, ["support@example.com", "sales@company.org"])

    def test_no_emails(self):
        find_emails = self._get_find_emails()
        result = find_emails("No emails here")
        self.assertEqual(result, [])

    def test_multiple_emails(self):
        find_emails = self._get_find_emails()
        result = find_emails("a@b.com, c@d.org, e@f.net")
        self.assertEqual(len(result), 3)


class TestScript20DirectoryListing(unittest.TestCase):
    """Test the directory listing function."""

    def test_list_directory(self):
        list_directory = _load_function("20_directory_listing.py", "list_directory", "\nlist_directory()")
        tmpdir = tempfile.mkdtemp()
        try:
            with open(os.path.join(tmpdir, "test.txt"), 'w') as f:
                f.write("test")
            os.makedirs(os.path.join(tmpdir, "subdir"))
            list_directory(tmpdir)  # Should not raise
        finally:
            shutil.rmtree(tmpdir)


class TestScript21BulkRename(unittest.TestCase):
    """Test the bulk rename function."""

    def test_bulk_rename(self):
        bulk_rename = _load_function("21_bulk_rename.py", "bulk_rename", "\nbulk_rename(")
        tmpdir = tempfile.mkdtemp()
        try:
            for name in ["a.txt", "b.txt", "c.txt"]:
                with open(os.path.join(tmpdir, name), 'w') as f:
                    f.write("test")
            bulk_rename(tmpdir, "img")
            files = sorted(os.listdir(tmpdir))
            for f in files:
                self.assertTrue(f.startswith("img_"))
            self.assertEqual(len(files), 3)
        finally:
            shutil.rmtree(tmpdir)


class TestScript27ZipCreator(unittest.TestCase):
    """Test the zip creator function."""

    def test_create_zip(self):
        create_zip = _load_function("27_zip_creator.py", "create_zip", "\nfor name")
        tmpdir = tempfile.mkdtemp()
        try:
            files = []
            for name in ["x.txt", "y.txt"]:
                path = os.path.join(tmpdir, name)
                with open(path, 'w') as f:
                    f.write("data")
                files.append(path)
            zip_path = os.path.join(tmpdir, "test.zip")
            create_zip(zip_path, files)
            self.assertTrue(os.path.exists(zip_path))
            with zipfile.ZipFile(zip_path, 'r') as zf:
                self.assertEqual(len(zf.namelist()), 2)
        finally:
            shutil.rmtree(tmpdir)


class TestScript28Unzip(unittest.TestCase):
    """Test the unzip function."""

    def test_unzip(self):
        unzip_fn = _load_function("28_unzip.py", "unzip", "\nunzip(")
        tmpdir = tempfile.mkdtemp()
        try:
            zip_path = os.path.join(tmpdir, "test.zip")
            with zipfile.ZipFile(zip_path, 'w') as zf:
                zf.writestr("hello.txt", "world")
            dest = os.path.join(tmpdir, "out")
            unzip_fn(zip_path, dest)
            self.assertTrue(os.path.exists(os.path.join(dest, "hello.txt")))
        finally:
            shutil.rmtree(tmpdir)


class TestScript22JsonReader(unittest.TestCase):
    """Test the JSON reader function."""

    def test_read_json(self):
        read_json = _load_function("22_json_reader.py", "read_json", "\ndata")
        tmpdir = tempfile.mkdtemp()
        try:
            json_path = os.path.join(tmpdir, "test.json")
            data = {"key": "value", "num": 42}
            with open(json_path, 'w') as f:
                json.dump(data, f)
            result = read_json(json_path)
            self.assertEqual(result["key"], "value")
            self.assertEqual(result["num"], 42)
        finally:
            shutil.rmtree(tmpdir)


class TestScript24SqliteCrud(unittest.TestCase):
    """Test the SQLite CRUD script logic."""

    def test_sqlite_operations(self):
        conn = sqlite3.connect(":memory:")
        cursor = conn.cursor()
        cursor.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, age INTEGER)")
        cursor.execute("INSERT INTO users (name, age) VALUES ('Alice', 30)")
        cursor.execute("INSERT INTO users (name, age) VALUES ('Bob', 25)")
        conn.commit()
        cursor.execute("SELECT * FROM users")
        rows = cursor.fetchall()
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0][1], "Alice")
        self.assertEqual(rows[1][1], "Bob")
        conn.close()


class TestScript16Countdown(unittest.TestCase):
    """Test the countdown timer function."""

    def test_countdown_zero(self):
        from unittest.mock import patch
        countdown = _load_function("16_countdown_timer.py", "countdown", "\ncountdown(")
        with patch("time.sleep"):
            countdown(0)  # Should not raise


class TestScriptsExist(unittest.TestCase):
    """Verify all 20 script files exist and are valid Python."""

    EXPECTED_FILES = [
        "11_guess_game.py",
        "12_rock_paper_scissors.py",
        "13_password_generator.py",
        "14_bmi_calculator.py",
        "15_word_counter.py",
        "16_countdown_timer.py",
        "17_stopwatch.py",
        "18_file_reader.py",
        "19_file_writer.py",
        "20_directory_listing.py",
        "21_bulk_rename.py",
        "22_json_reader.py",
        "23_csv_reader.py",
        "24_sqlite_crud.py",
        "25_http_get.py",
        "26_hash_generator.py",
        "27_zip_creator.py",
        "28_unzip.py",
        "29_web_scraper.py",
        "30_regex_email_finder.py",
    ]

    def test_all_scripts_exist(self):
        scripts_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts")
        for filename in self.EXPECTED_FILES:
            path = os.path.join(scripts_dir, filename)
            self.assertTrue(os.path.exists(path), f"Missing: {filename}")

    def test_all_scripts_are_valid_python(self):
        scripts_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts")
        for filename in self.EXPECTED_FILES:
            path = os.path.join(scripts_dir, filename)
            with open(path, 'r') as f:
                source = f.read()
            try:
                compile(source, filename, "exec")
            except SyntaxError as e:
                self.fail(f"Syntax error in {filename}: {e}")


if __name__ == "__main__":
    unittest.main()
