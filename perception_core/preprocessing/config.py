"""Validated configuration for the reusable Phase 02 image pipeline."""

from dataclasses import dataclass
from typing import Any


class PreprocessingConfigurationError(ValueError):
    """Raised when a preprocessing setting is unsafe or inconsistent."""


def _odd_pair(value: Any, name: str) -> tuple[int, int]:
    if not isinstance(value, (tuple, list)) or len(value) != 2:
        raise PreprocessingConfigurationError(f"{name} must contain two integers")
    pair = tuple(value)
    if any(type(item) is not int or item < 1 or item % 2 == 0 for item in pair):
        raise PreprocessingConfigurationError(f"{name} must contain positive odd integers")
    return pair  # type: ignore[return-value]


@dataclass(frozen=True)
class PreprocessingConfig:
    """Pure image-operation settings; no camera or actuator settings are accepted."""

    resize: tuple[int, int] | None = None
    color_space: str = "BGR"
    normalize: bool = False
    blur_kernel: tuple[int, int] = (5, 5)
    blur_sigma: float = 0.0
    canny_low: float = 50.0
    canny_high: float = 150.0
    threshold_mode: str = "binary"
    threshold_value: float = 127.0
    adaptive_block_size: int = 11
    adaptive_c: float = 2.0
    contour_retrieval: str = "external"
    contour_approximation: str = "simple"

    def __post_init__(self) -> None:
        if self.resize is not None:
            if (not isinstance(self.resize, (tuple, list)) or len(self.resize) != 2
                    or any(type(v) is not int or v < 1 for v in self.resize)):
                raise PreprocessingConfigurationError("resize must be [width, height] positive integers")
            object.__setattr__(self, "resize", tuple(self.resize))
        if not isinstance(self.color_space, str) or self.color_space.upper() not in {"BGR", "RGB", "GRAY", "HSV"}:
            raise PreprocessingConfigurationError("color_space must be BGR, RGB, GRAY or HSV")
        if type(self.normalize) is not bool:
            raise PreprocessingConfigurationError("normalize must be boolean")
        object.__setattr__(self, "blur_kernel", _odd_pair(self.blur_kernel, "blur_kernel"))
        if self.blur_sigma < 0 or self.canny_low < 0 or self.canny_high <= self.canny_low:
            raise PreprocessingConfigurationError("blur/canny values are invalid")
        if self.threshold_mode not in {"none", "binary", "otsu", "adaptive"}:
            raise PreprocessingConfigurationError("unsupported threshold_mode")
        if not 0 <= self.threshold_value <= 255:
            raise PreprocessingConfigurationError("threshold_value must be within 0..255")
        if type(self.adaptive_block_size) is not int or self.adaptive_block_size < 3 or self.adaptive_block_size % 2 == 0:
            raise PreprocessingConfigurationError("adaptive_block_size must be a positive odd integer >= 3")
        if self.contour_retrieval not in {"external", "list", "tree", "ccomp"}:
            raise PreprocessingConfigurationError("unsupported contour_retrieval")
        if self.contour_approximation not in {"simple", "none"}:
            raise PreprocessingConfigurationError("unsupported contour_approximation")

    @classmethod
    def from_mapping(cls, mapping: dict[str, Any]) -> "PreprocessingConfig":
        """Build a config from JSON/YAML-like data without accepting unknown keys."""
        allowed = {field for field in cls.__dataclass_fields__}
        unknown = set(mapping) - allowed
        if unknown:
            raise PreprocessingConfigurationError(f"unknown preprocessing fields: {sorted(unknown)}")
        return cls(**mapping)
