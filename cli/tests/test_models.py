from flashi.core.models import (
    AudioConfig, Lang, Category, Level, Word, Translation, ModelConfig, PicturesConfig, Config,
)


class TestLang:
    def test_from_dict(self):
        lang = Lang.from_dict({"id": "es", "name": "Español"})
        assert lang.id == "es"
        assert lang.name == "Español"


class TestCategory:
    def test_from_dict(self):
        cat = Category.from_dict({"code": "vehicles"})
        assert cat.code == "vehicles"


class TestLevel:
    def test_from_dict(self):
        level = Level.from_dict({"code": "beginner"})
        assert level.code == "beginner"


class TestWord:
    def test_from_dict(self):
        w = Word.from_dict({
            "word": "car",
            "category_code": "vehicles",
            "level_code": "beginner",
            "pictogram_prompt": "A red car",
        })
        assert w.word == "car"
        assert w.category_code == "vehicles"
        assert w.level_code == "beginner"
        assert w.pictogram_prompt == "A red car"

    def test_to_dict(self):
        w = Word(word="car", category_code="vehicles", level_code="beginner", pictogram_prompt="A car")
        d = w.to_dict()
        assert d["word"] == "car"
        assert d["category_code"] == "vehicles"


class TestTranslation:
    def test_from_dict(self):
        t = Translation.from_dict({
            "word": "car",
            "category_code": "vehicles",
            "level_code": "beginner",
            "genre": "masculine",
            "translation": "coche",
            "translation_with_article": "el coche",
        })
        assert t.word == "car"
        assert t.genre == "masculine"
        assert t.translation == "coche"

    def test_to_dict(self):
        t = Translation(
            word="car", category_code="vehicles", level_code="beginner",
            genre="masculine", translation="coche", translation_with_article="el coche",
        )
        d = t.to_dict()
        assert d["translation"] == "coche"


class TestModelConfig:
    def test_from_dict_full(self):
        mc = ModelConfig.from_dict({"model": "gpt-4", "base_url": "http://test", "api_key": "key123"})
        assert mc.model == "gpt-4"
        assert mc.base_url == "http://test"
        assert mc.api_key == "key123"

    def test_from_dict_minimal(self):
        mc = ModelConfig.from_dict({})
        assert mc.model == ""
        assert mc.base_url == ""
        assert mc.api_key is None


class TestPicturesConfig:
    def test_from_dict(self):
        pc = PicturesConfig.from_dict({
            "model": "sd", "base_url": "http://test", "base_prompt": "prompt: ",
        })
        assert pc.base_prompt == "prompt: "

    def test_default_base_prompt(self):
        pc = PicturesConfig.from_dict({"model": "sd", "base_url": "http://test"})
        assert pc.base_prompt == ""


class TestAudioConfig:
    def test_from_dict(self):
        ac = AudioConfig.from_dict({
            "model": "tts-1", "base_url": "http://test", "voice": "af_bella",
        })
        assert ac.voice == "af_bella"

    def test_default_voice(self):
        ac = AudioConfig.from_dict({"model": "tts-1", "base_url": "http://test"})
        assert ac.voice == "alloy"


class TestConfig:
    def test_from_dict_full(self):
        cfg = Config.from_dict({
            "text": {"model": "t1", "base_url": "http://t1"},
            "pictures": {"model": "p1", "base_url": "http://p1", "base_prompt": "bp: "},
            "audio": {"model": "a1", "base_url": "http://a1", "voice": "custom"},
        })
        assert cfg.text.model == "t1"
        assert cfg.pictures.base_prompt == "bp: "
        assert cfg.audio.model == "a1"
        assert cfg.audio.voice == "custom"

    def test_from_dict_empty(self):
        cfg = Config.from_dict({})
        assert cfg.text.model == ""
        assert cfg.pictures.base_prompt == ""
        assert isinstance(cfg.audio, AudioConfig)
        assert cfg.audio.voice == "alloy"
