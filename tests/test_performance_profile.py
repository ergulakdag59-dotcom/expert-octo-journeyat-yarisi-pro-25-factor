from app.performance_profile import analyze_performance_profile

def test_profile_groups_surface_and_distance():
    history = [
        {"surface": "Kum", "distance": 1200, "group": "Maiden", "finish_position": 1, "field_size": 10},
        {"surface": "Kum", "distance": 1400, "group": "Şartlı 3", "finish_position": 2, "field_size": 9},
        {"surface": "Çim", "distance": 1600, "group": "KV-6", "finish_position": 5, "field_size": 12},
    ]
    result = analyze_performance_profile(history, {"surface": "Kum", "distance": 1200, "group": "Maiden"})
    assert result["surface"]["kum"]["starts"] == 2
    assert result["surface"]["kum"]["win_rate_pct"] == 50.0
    assert result["distance_bands"]["1000-1200"]["wins"] == 1
    assert result["groups"]["maiden"]["win_rate_pct"] == 100.0
    assert result["target_match"]["starts"] == 1

def test_empty_history_is_not_invented():
    result = analyze_performance_profile([])
    assert result["status"] == "yetersiz_veri"
    assert result["total_starts"] == 0
