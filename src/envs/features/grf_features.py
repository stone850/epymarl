from .base import FeatureExtractor


class GRFFeatureExtractor(FeatureExtractor):
    """Google Research Football feature extractor placeholder."""

    def transform(self, timestep):
        return {"raw": timestep}
