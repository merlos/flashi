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
    word: str
    category_code: str
    level_code: str
    pictogram_prompt: str

    @classmethod
    def from_dict(cls, d: dict) -> "Word":
        return cls(
            word=d["word"],
            category_code=d["category_code"],
            level_code=d["level_code"],
            pictogram_prompt=d["pictogram_prompt"],
        )

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Translation:
    word: str
    category_code: str
    level_code: str
    genre: str
    translation: str
    translation_with_article: str

    @classmethod
    def from_dict(cls, d: dict) -> "Translation":
        return cls(
            word=d["word"],
            category_code=d["category_code"],
            level_code=d["level_code"],
            genre=d["genre"],
            translation=d["translation"],
            translation_with_article=d["translation_with_article"],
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

    @classmethod
    def from_dict(cls, d: dict) -> "AudioConfig":
        return cls(
            model=d.get("model", ""),
            base_url=d.get("base_url", ""),
            api_key=d.get("api_key"),
            provider=d.get("provider"),
            voice=d.get("voice", "alloy"),
        )


@dataclass
class Config:
    text: ModelConfig = field(default_factory=lambda: ModelConfig(model="", base_url=""))
    pictures: PicturesConfig = field(default_factory=lambda: PicturesConfig(model="", base_url=""))
    audio: AudioConfig = field(default_factory=lambda: AudioConfig(model="", base_url=""))

    @classmethod
    def from_dict(cls, d: dict) -> "Config":
        return cls(
            text=ModelConfig.from_dict(d.get("text", {})),
            pictures=PicturesConfig.from_dict(d.get("pictures", {})),
            audio=AudioConfig.from_dict(d.get("audio", {})),
        )
