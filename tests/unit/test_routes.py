from shared.models.routes import ROUTES


def test_five_bangalore_routes_defined():
    assert len(ROUTES) == 5
    ids = {r.route_id for r in ROUTES}
    assert "whitefield_electronic_city" in ids
    assert "hsr_bellandur" in ids


def test_routes_have_baselines():
    for route in ROUTES:
        assert route.baseline_free_flow_sec > 0
        assert route.baseline_distance_m > 0
