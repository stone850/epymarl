from .base import FeatureExtractor


class SMACv2FeatureExtractor(FeatureExtractor):
    """SMACv2 feature extractor placeholder."""

    def transform(self, timestep):
        return {"raw": timestep}
