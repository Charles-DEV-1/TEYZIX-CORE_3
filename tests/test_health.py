def test_health(client):
    res = client.get('/health/')
    assert res.status_code in (200, 500)
    body = res.get_json()
    data = body.get('data') or body
    assert 'status' in data
