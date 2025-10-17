import time

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint_performance():
    """Test NFR-01: API performance requirement (p95 ≤ 200ms)"""
    response_times = []

    # Measure response time for 10 requests
    for _ in range(10):
        start_time = time.time()
        response = client.get("/health")
        end_time = time.time()

        assert response.status_code == 200
        response_time_ms = (end_time - start_time) * 1000
        response_times.append(response_time_ms)

    # Calculate p95 (95th percentile)
    response_times.sort()
    p95_index = int(0.95 * len(response_times))
    p95_response_time = response_times[p95_index]

    # NFR-01: p95 ≤ 200ms
    assert (
        p95_response_time <= 200
    ), f"p95 response time {p95_response_time:.2f}ms exceeds 200ms threshold"


def test_health_endpoint_availability():
    """Test NFR-02: Service availability requirement"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_error_rate_under_load():
    """Test NFR-01: Error rate ≤ 1% under load"""
    error_count = 0
    total_requests = 100

    for _ in range(total_requests):
        response = client.get("/health")
        if response.status_code != 200:
            error_count += 1

    error_rate = (error_count / total_requests) * 100
    # NFR-01: Error rate ≤ 1%
    assert error_rate <= 1.0, f"Error rate {error_rate:.2f}% exceeds 1% threshold"
