import dataclasses
from dataclasses import dataclass, field, asdict
from typing import Optional


@dataclass
class Lang:
    id: str
    name: str

    @classmethod
    def from_dict(cls, d: dict) -> "Lang":
        return cls(id=d["id"], name=d["name"])


@dataclass
class Category:
    code: str

    @classmethod
    def from_dict(cls, d: dict) -> "Category":
        return cls(code=d["code"])


@dataclass
class Level:
    code: str

    @classmethod
    def from_dict(cls, d: dict) -> "Level":
        return cls(code=d["code"])


@dataclass
class Word:
    sense_id: str
    word: str
    part_of_speech: str
    definition: str
    category_code: str
    level_code: str
    image_prompt: str
    image_prompt_mode: str

    @classmethod
    def from_dict(cls, d: dict) -> "Word":
        return cls(
            sense_id=d["sense_id"],
            word=d["word"],
            part_of_speech=d["part_of_speech"],
            definition=d["definition"],
            category_code=d["category_code"],
            level_code=d["level_code"],
            image_prompt=d["image_prompt"],
            image_prompt_mode=d["image_prompt_mode"],
        )

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Translation:
    sense_id: str
    word: str
    part_of_speech: str
    definition: str
    category_code: str
    level_code: str
    grammatical_gender: Optional[str]
    translation: str
    translation_with_article: Optional[str]

    @classmethod
    def from_dict(cls, d: dict) -> "Translation":
        return cls(
            sense_id=d["sense_id"],
            word=d["word"],
            part_of_speech=d["part_of_speech"],
            definition=d["definition"],
            category_code=d["category_code"],
            level_code=d["level_code"],
            grammatical_gender=d.get("grammatical_gender"),
            translation=d["translation"],
            translation_with_article=d.get("translation_with_article"),
        )

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ModelConfig:
    model: str
    base_url: str
    api_key: Optional[str] = None
    provider: Optional[str] = None

    @classmethod
    def from_dict(cls, d: dict) -> "ModelConfig":
        return cls(
            model=d.get("model", ""),
            base_url=d.get("base_url", ""),
            api_key=d.get("api_key"),
            provider=d.get("provider"),
        )

    def full_model(self) -> str:
        if self.provider:
            return f"{self.provider}/{self.model}"
        return self.model


@dataclass
class PicturesConfig(ModelConfig):
    base_prompt: str = ""

    @classmethod
    def from_dict(cls, d: dict) -> "PicturesConfig":
        return cls(
            model=d.get("model", ""),
            base_url=d.get("base_url", ""),
            api_key=d.get("api_key"),
            provider=d.get("provider"),
            base_prompt=d.get("base_prompt", ""),
        )


@dataclass
class AudioConfig(ModelConfig):
    voice: str = "alloy"
    languages: dict[str, dict] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, d: dict) -> "AudioConfig":
        return cls(
            model=d.get("model", ""),
            base_url=d.get("base_url", ""),
            api_key=d.get("api_key"),
            provider=d.get("provider"),
            voice=d.get("voice", "alloy"),
            languages=d.get("languages", {}),
        )

    def for_language(self, lang: str) -> "AudioConfig":
        overrides = self.languages.get(lang, {})
        if not overrides:
            return self
        return dataclasses.replace(
            self,
            model=overrides.get("model", self.model),
            base_url=overrides.get("base_url", self.base_url),
            api_key=overrides.get("api_key", self.api_key),
            provider=overrides.get("provider", self.provider),
            voice=overrides.get("voice", self.voice),
        )


@dataclass
class TranslateConfig:
    batch_size: int = 50

    @classmethod
    def from_dict(cls, d: dict) -> "TranslateConfig":
        return cls(batch_size=d.get("batch_size", 50))


@dataclass
class Config:
    text: ModelConfig = field(default_factory=lambda: ModelConfig(model="", base_url=""))
    pictures: PicturesConfig = field(default_factory=lambda: PicturesConfig(model="", base_url=""))
    audio: AudioConfig = field(default_factory=lambda: AudioConfig(model="", base_url=""))
    translate: TranslateConfig = field(default_factory=TranslateConfig)

    @classmethod
    def from_dict(cls, d: dict) -> "Config":
        return cls(
            text=ModelConfig.from_dict(d.get("text", {})),
            pictures=PicturesConfig.from_dict(d.get("pictures", {})),
            audio=AudioConfig.from_dict(d.get("audio", {})),
            translate=TranslateConfig.from_dict(d.get("translate", {})),
        )
