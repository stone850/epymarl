from .base import FeatureExtractor


class MPE2FeatureExtractor(FeatureExtractor):
    """MPE2 feature extractor placeholder."""

    def transform(self, timestep):
        return {"raw": timestep}
