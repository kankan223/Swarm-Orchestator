# Swarm Integrity Test Suite

Comprehensive test suite for validating Email 2.0, Social 2.0, and Dashboard real-time synchronization in the Event Logistics Swarm (ELS) system.

## 🎯 Test Coverage

### 1. Agent Data-Leak Tests (`test_agents_2_0.py`)
- **Email Agent Logic**: Validates segmentation between Speaker vs Attendee roles
- **Content Verification**: Ensures proper keywords in generated emails
- **Social Media Agent**: Validates JSON structure and platform-specific content
- **Data Leak Prevention**: Checks for sensitive data exposure

### 2. API Resilience Tests (`test_api_resilience.py`)
- **404/422 Handling**: Tests endpoint availability and validation
- **Event ID Validation**: Ensures string vs UUID handling
- **Error Recovery**: Provides specific FastAPI route suggestions
- **Connection Resilience**: Tests server availability and timeouts

### 3. WebSocket Validation (`test_websocket_validation.py`)
- **Real-time Communication**: Validates WebSocket stream integrity
- **Message Structure**: Ensures proper JSON format with required fields
- **Agent Status Updates**: Verifies real-time agent state changes
- **Mock Swarm Integration**: Tests live data flow during swarm execution

### 4. Database Sync Tests (`test_database_sync.py`)
- **Demo Data Verification**: Validates TechSummit 2026 data completeness
- **Participant Count**: Ensures exactly 50 participants as expected
- **Data Quality**: Checks role diversity and company representation
- **Approval System**: Validates approval queue data integrity

## 🚀 Quick Start

### Prerequisites
```bash
# Install required dependencies
pip install requests websockets aiohttp

# Ensure backend server is running
cd backend && python main-demo.py

# Ensure frontend is running (optional for some tests)
cd frontend && npm run dev
```

### Run Complete Test Suite
```bash
cd tests
python run_integrity_suite.py
```

### Run Individual Test Modules
```bash
# Agent logic tests
python test_agents_2_0.py

# API resilience tests
python test_api_resilience.py

# WebSocket validation
python test_websocket_validation.py

# Database sync tests
python test_database_sync.py
```

## 📊 Test Results

### Expected Output Format
```
🚀 SWARM INTEGRITY TEST SUITE v1.0
🔍 Testing Email 2.0, Social 2.0, and Dashboard Real-time Synchronization
================================================================================

📊 OVERALL RESULTS:
   ✅ Passed: 15
   ❌ Failed: 0
   📊 Total:  15
   🎯 Success Rate: 100.0%

🎉 ALL TESTS PASSED! System is ready for production deployment.
```

### Critical Test Cases

#### Agent Logic Validation
- ✅ Speaker emails contain "Technical Requirements"
- ✅ Student emails contain "Registration"
- ✅ Social media returns valid JSON with character limits
- ✅ No sensitive data leakage in generated content

#### API Endpoint Resilience
- ✅ `/api/approvals/demo-event` returns 200 with approval list
- ✅ `/api/swarm/demo-event/start` accepts string event_id (not UUID)
- ✅ Proper 404 handling with route suggestions
- ✅ 422 validation for invalid data types

#### WebSocket Stream Integrity
- ✅ Connection established to `ws://localhost:8000/ws/events`
- ✅ Receives valid JSON with `agent_name` and `status` fields
- ✅ Mock swarm triggers real-time updates
- ✅ Message structure validation passes

#### Database Synchronization
- ✅ TechSummit 2026 event exists in database
- ✅ Exactly 50 participants found (count validation)
- ✅ Approval queue contains pending items
- ✅ Session data integrity verified

## 🔧 Troubleshooting

### Common Issues

#### WebSocket Tests Fail
```bash
# Install WebSocket dependencies
pip install websockets aiohttp

# Ensure backend server supports WebSocket
# Check that main-demo.py is running
```

#### Database Tests Fail
```bash
# Check database location
ls -la backend/els_dev.db

# Seed demo data if missing
cd backend && python seed_demo_data.py
```

#### API Tests Fail
```bash
# Verify backend server is running
curl http://localhost:8000/health

# Check for port conflicts
netstat -an | grep 8000
```

#### Agent Tests Fail
```bash
# Check Python path and imports
export PYTHONPATH="${PYTHONPATH}:$(pwd)/backend"

# Verify agent files exist
ls backend/app/agents/
```

### Debug Mode
Add debug output by setting environment variable:
```bash
export DEBUG_TESTS=1
python run_integrity_suite.py
```

## 📋 Test Configuration

### Environment Variables
- `DEBUG_TESTS=1`: Enable verbose debugging output
- `TEST_DB_PATH=/path/to/test.db`: Custom database location
- `TEST_WS_URL=ws://localhost:8000/ws/events`: Custom WebSocket URL

### Test Data Requirements
- Database must contain "TechSummit 2026" event
- Exactly 50 participants with diverse roles
- Approval queue with pending items
- Session data with speaker assignments

## 🔄 Continuous Integration

### GitHub Actions Integration
```yaml
name: Swarm Integrity Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Setup Python
        uses: actions/setup-python@v2
        with:
          python-version: '3.9'
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install requests websockets aiohttp
      - name: Run Integrity Tests
        run: |
          cd tests
          python run_integrity_suite.py
```

## 📈 Performance Metrics

### Test Execution Times
- Agent Tests: ~2-3 seconds
- API Tests: ~5-10 seconds
- WebSocket Tests: ~15 seconds (includes listening period)
- Database Tests: ~1-2 seconds
- **Total Suite**: ~25-30 seconds

### Success Criteria
- **100% Pass Rate**: All tests must pass for production deployment
- **Response Time**: API endpoints < 1 second
- **WebSocket Latency**: Real-time updates < 100ms
- **Data Integrity**: Zero data corruption or leakage

## 🚨 Alert Thresholds

### Critical Failures (Block Deployment)
- Any API endpoint returning 404/422
- WebSocket connection failures
- Database count mismatches
- Agent logic errors

### Warnings (Monitor)
- Slow API response times (> 2 seconds)
- WebSocket message delays
- Database query performance
- Memory usage during tests

## 📞 Support

For test suite issues:
1. Check this README for troubleshooting
2. Review test output for specific error messages
3. Verify all prerequisites are met
4. Run individual test modules for isolated debugging

---

**Note**: This test suite is designed for the ELS (Event Logistics Swarm) system and requires the backend server to be running with demo data seeded.
