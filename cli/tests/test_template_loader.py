from flashi.core.template_loader import load_csv_template, load_prompt_template, TEMPLATES_DIR, PROMPTS_DIR


class TestLoadCsvTemplate:
    def test_loads_langs(self):
        content = load_csv_template("langs.csv")
        assert "en,English" in content
        assert "es,Español" in content

    def test_loads_categories(self):
        content = load_csv_template("categories.csv")
        assert "vehicles" in content
        assert "food" in content
        assert "city" in content

    def test_loads_levels(self):
        content = load_csv_template("levels.csv")
        assert "beginner" in content
        assert "power_user" in content

    def test_loads_words(self):
        content = load_csv_template("words.csv")
        assert "car" in content
        assert "sense_id,word,part_of_speech,definition" in content.splitlines()[0]

    def test_missing_template_raises(self):
        import pytest
        with pytest.raises(FileNotFoundError):
            load_csv_template("nonexistent.csv")


class TestLoadPromptTemplate:
    def test_loads_new_words(self):
        content = load_prompt_template("new_words.txt")
        assert "{categories}" in content
        assert "{existing_senses}" in content
        assert "{count}" in content

    def test_loads_translate(self):
        content = load_prompt_template("translate.txt")
        assert "{target_language}" in content
        assert "{words_json}" in content

    def test_loads_paint(self):
        content = load_prompt_template("paint.txt")
        assert "{base_prompt}" in content
        assert "{image_prompt}" in content
        assert "{definition}" in content

    def test_loads_speak(self):
        content = load_prompt_template("speak.txt")
        assert "{translation}" in content
