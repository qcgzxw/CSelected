def test_legacy_raw_models_are_not_exported_from_app_models():
    import app.models as models

    assert models.__all__ == ["Brand", "Cpu", "Router", "RouterHighlight", "RouterPrice", "RouterSpec"]

    for name in (
        "CpuChip",
        "CpuAlias",
        "ExtractedEntity",
        "ExtractionRun",
        "FieldEvidence",
        "RawRouterRecord",
        "RouterCommerceLink",
        "RouterEditorial",
        "RouterFirmwareSupport",
        "RouterModel",
        "RouterScore",
        "RouterSeries",
        "RouterSourceLink",
        "SourcePage",
        "SourceSite",
    ):
        assert not hasattr(models, name)
