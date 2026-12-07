class InvalidSetupError(ValueError):
    """The input is well formed but describes a planet or robot that can't exist,
    e.g. a planet larger than allowed or a robot starting off the grid."""
