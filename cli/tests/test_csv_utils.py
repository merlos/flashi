import os
import tempfile

from flashi.core.csv_utils import (
    read_csv, write_csv, append_csv, read_jsonl, append_jsonl, deduplicate_words,
)


class TestReadCsv:
    def test_reads_csv(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "test.csv")
            with open(path, "w") as f:
                f.write("a,b\n1,2\n3,4\n")
            data = read_csv(path)
            assert data == [{"a": "1", "b": "2"}, {"a": "3", "b": "4"}]

    def test_missing_file_returns_empty(self):
        assert read_csv("/nonexistent/path.csv") == []


class TestWriteCsv:
    def test_writes_csv(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "out.csv")
            data = [{"x": "1", "y": "2"}, {"x": "3", "y": "4"}]
            write_csv(path, data)
            result = read_csv(path)
            assert result == data

    def test_empty_data(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "empty.csv")
            write_csv(path, [])
            assert not os.path.exists(path) or os.path.getsize(path) == 0

    def test_writes_with_custom_fieldnames(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "custom.csv")
            data = [{"a": "1", "b": "2"}]
            write_csv(path, data, fieldnames=["b", "a"])
            result = read_csv(path)
            assert result == [{"b": "2", "a": "1"}]


class TestAppendCsv:
    def test_appends_to_existing(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "append.csv")
            write_csv(path, [{"a": "1"}])
            append_csv(path, [{"a": "2"}])
            result = read_csv(path)
            assert len(result) == 2

    def test_appends_to_new_file(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "new.csv")
            append_csv(path, [{"a": "1"}])
            result = read_csv(path)
            assert result == [{"a": "1"}]

    def test_appends_empty(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "empty.csv")
            append_csv(path, [])
            assert not os.path.exists(path)


class TestReadJsonl:
    def test_reads_jsonl(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "data.jsonl")
            with open(path, "w") as f:
                f.write('{"a": 1}\n{"b": 2}\n')
            result = read_jsonl(path)
            assert result == [{"a": 1}, {"b": 2}]

    def test_missing_file_returns_empty(self):
        assert read_jsonl("/nonexistent/path.jsonl") == []

    def test_skips_empty_lines(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "data.jsonl")
            with open(path, "w") as f:
                f.write('{"a": 1}\n\n{"b": 2}\n')
            result = read_jsonl(path)
            assert result == [{"a": 1}, {"b": 2}]


class TestAppendJsonl:
    def test_appends_to_new_file(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "out.jsonl")
            append_jsonl(path, [{"a": 1}, {"b": 2}])
            result = read_jsonl(path)
            assert result == [{"a": 1}, {"b": 2}]

    def test_appends_to_existing(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "out.jsonl")
            append_jsonl(path, [{"a": 1}])
            append_jsonl(path, [{"b": 2}])
            result = read_jsonl(path)
            assert result == [{"a": 1}, {"b": 2}]


class TestDeduplicateWords:
    def test_removes_duplicates_by_word(self):
        data = [
            {"word": "car", "category_code": "a"},
            {"word": "car", "category_code": "b"},
            {"word": "dog", "category_code": "a"},
        ]
        result = deduplicate_words(data)
        assert len(result) == 2
        assert result[0]["word"] == "car"

    def test_case_insensitive(self):
        data = [
            {"word": "Car", "category_code": "a"},
            {"word": "car", "category_code": "b"},
        ]
        result = deduplicate_words(data)
        assert len(result) == 1

    def test_empty_list(self):
        assert deduplicate_words([]) == []

    def test_skips_empty_word(self):
        data = [{"word": "", "category_code": "a"}, {"word": "dog", "category_code": "b"}]
        result = deduplicate_words(data)
        assert len(result) == 1
