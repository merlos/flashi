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
            "sense_id": "car-vehicle",
            "word": "car",
            "part_of_speech": "noun",
            "definition": "a road vehicle",
            "category_code": "vehicles",
            "level_code": "beginner",
            "image_prompt": "a red car",
            "image_prompt_mode": "styled",
        })
        assert w.word == "car"
        assert w.category_code == "vehicles"
        assert w.level_code == "beginner"
        assert w.image_prompt == "a red car"

    def test_to_dict(self):
        w = Word(
            sense_id="car-vehicle", word="car", part_of_speech="noun",
            definition="a road vehicle", category_code="vehicles", level_code="beginner",
            image_prompt="a car", image_prompt_mode="styled",
        )
        d = w.to_dict()
        assert d["word"] == "car"
        assert d["category_code"] == "vehicles"


class TestTranslation:
    def test_from_dict(self):
        t = Translation.from_dict({
            "sense_id": "car-vehicle",
            "word": "car",
            "part_of_speech": "noun",
            "definition": "a road vehicle",
            "category_code": "vehicles",
            "level_code": "beginner",
            "grammatical_gender": "masculine",
            "translation": "coche",
            "translation_with_article": "el coche",
        })
        assert t.word == "car"
        assert t.grammatical_gender == "masculine"
        assert t.translation == "coche"

    def test_to_dict(self):
        t = Translation(
            sense_id="car-vehicle", word="car", part_of_speech="noun",
            definition="a road vehicle", category_code="vehicles", level_code="beginner",
            grammatical_gender="masculine", translation="coche", translation_with_article="el coche",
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

    def test_from_dict_with_languages(self):
        ac = AudioConfig.from_dict({
            "model": "tts-1",
            "base_url": "http://test",
            "languages": {
                "es": {"voice": "af_heart"},
                "fr": {"voice": "alloy", "model": "tts-1-hd"},
            },
        })
        assert ac.languages["es"]["voice"] == "af_heart"
        assert ac.languages["fr"]["model"] == "tts-1-hd"

    def test_for_language_no_override_returns_self(self):
        ac = AudioConfig(model="tts-1", base_url="http://test", voice="af_bella")
        result = ac.for_language("de")
        assert result is ac

    def test_for_language_overrides_voice(self):
        ac = AudioConfig(
            model="tts-1", base_url="http://test", voice="af_bella",
            languages={"es": {"voice": "af_heart"}},
        )
        result = ac.for_language("es")
        assert result.voice == "af_heart"
        assert result.model == "tts-1"
        assert result.base_url == "http://test"

    def test_for_language_overrides_multiple_fields(self):
        ac = AudioConfig(
            model="tts-1", base_url="http://test", voice="af_bella",
            languages={"fr": {"voice": "alloy", "base_url": "http://fr-tts"}},
        )
        result = ac.for_language("fr")
        assert result.voice == "alloy"
        assert result.base_url == "http://fr-tts"
        assert result.model == "tts-1"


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
