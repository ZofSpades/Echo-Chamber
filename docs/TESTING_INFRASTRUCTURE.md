# 🧪 Testing Infrastructure Guide

## 🎯 Testing Strategy

Echo Chamber uses a multi-layered testing approach:
1. **Unit Tests** - Test individual functions and components
2. **Integration Tests** - Test component interactions
3. **E2E Tests** - Test complete user flows (optional)
4. **Accessibility Tests** - Automated WCAG compliance checks

**Goal:** > 70% code coverage for critical paths

---

## 🛠️ Testing Stack

### Frontend Testing
```
Tool               Purpose                           Status
══════════════════════════════════════════════════════════════
Vitest             Unit test runner (Vite native)    📋 Planned
React Testing Lib  Component testing                 📋 Planned
jest-axe           Accessibility testing             📋 Planned
MSW                API mocking                       📋 Planned
Playwright         E2E testing (optional)            📋 Future
```

### Backend Testing
```
Tool               Purpose                           Status
══════════════════════════════════════════════════════════════
pytest             Unit & integration tests          📋 Planned
pytest-asyncio     Async test support                📋 Planned
pytest-cov         Coverage reporting                📋 Planned
httpx              API client for tests              📋 Planned
```

---

## 📦 Installation Guide

### Frontend Setup

#### Install Vitest & Testing Libraries
```bash
cd frontend

# Core testing tools
npm install -D vitest @vitest/ui
npm install -D @testing-library/react @testing-library/jest-dom
npm install -D @testing-library/user-event
npm install -D jsdom

# Accessibility testing
npm install -D jest-axe

# API mocking
npm install -D msw
```

#### Update package.json
```json
{
  "scripts": {
    "test": "vitest",
    "test:ui": "vitest --ui",
    "test:coverage": "vitest --coverage",
    "test:run": "vitest run"
  }
}
```

#### Create vitest.config.ts
```typescript
import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'
import path from 'path'

export default defineConfig({
  plugins: [react()],
  test: {
    globals: true,
    environment: 'jsdom',
    setupFiles: ['./src/test/setup.ts'],
    coverage: {
      provider: 'v8',
      reporter: ['text', 'json', 'html'],
      exclude: [
        'node_modules/',
        'src/test/',
        '**/*.d.ts',
        '**/*.config.*',
        '**/mockData',
      ],
    },
  },
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
    },
  },
})
```

#### Create test setup file
```typescript
// src/test/setup.ts
import { expect, afterEach } from 'vitest'
import { cleanup } from '@testing-library/react'
import '@testing-library/jest-dom'

// Cleanup after each test
afterEach(() => {
  cleanup()
})

// Mock window.matchMedia
Object.defineProperty(window, 'matchMedia', {
  writable: true,
  value: vi.fn().mockImplementation(query => ({
    matches: false,
    media: query,
    onchange: null,
    addListener: vi.fn(),
    removeListener: vi.fn(),
    addEventListener: vi.fn(),
    removeEventListener: vi.fn(),
    dispatchEvent: vi.fn(),
  })),
})

// Mock IntersectionObserver
global.IntersectionObserver = class IntersectionObserver {
  constructor() {}
  disconnect() {}
  observe() {}
  takeRecords() {
    return []
  }
  unobserve() {}
}
```

### Backend Setup

#### Install pytest & Testing Libraries
```bash
cd backend

# Activate virtual environment
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows

# Install testing tools
pip install pytest pytest-asyncio pytest-cov httpx
```

#### Create pytest.ini
```ini
[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
asyncio_mode = auto
addopts = 
    --verbose
    --cov=.
    --cov-report=html
    --cov-report=term-missing
    --cov-exclude=tests/*
```

---

## ✅ Example Test Files

### Frontend Unit Test Example

#### ErrorMessage.test.tsx
```typescript
import { describe, it, expect, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import ErrorMessage from './ErrorMessage'

describe('ErrorMessage Component', () => {
  it('renders error message correctly', () => {
    render(
      <ErrorMessage 
        message="Test error message" 
        onDismiss={() => {}} 
      />
    )
    
    expect(screen.getByText('Test error message')).toBeInTheDocument()
  })

  it('calls onDismiss when close button clicked', async () => {
    const handleDismiss = vi.fn()
    const user = userEvent.setup()
    
    render(
      <ErrorMessage 
        message="Test error" 
        onDismiss={handleDismiss} 
      />
    )
    
    const closeButton = screen.getByRole('button', { name: /dismiss/i })
    await user.click(closeButton)
    
    expect(handleDismiss).toHaveBeenCalledTimes(1)
  })

  it('renders different types correctly', () => {
    const { rerender } = render(
      <ErrorMessage 
        message="Error" 
        type="error" 
        onDismiss={() => {}} 
      />
    )
    
    expect(screen.getByRole('alert')).toHaveClass('error-message-error')
    
    rerender(
      <ErrorMessage 
        message="Warning" 
        type="warning" 
        onDismiss={() => {}} 
      />
    )
    
    expect(screen.getByRole('alert')).toHaveClass('error-message-warning')
  })
})
```

#### LoadingSpinner.test.tsx
```typescript
import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import LoadingSpinner from './LoadingSpinner'

describe('LoadingSpinner Component', () => {
  it('renders with default props', () => {
    render(<LoadingSpinner />)
    expect(screen.getByRole('status')).toBeInTheDocument()
  })

  it('renders text when provided', () => {
    render(<LoadingSpinner text="Loading data..." />)
    expect(screen.getByText('Loading data...')).toBeInTheDocument()
  })

  it('renders correct size class', () => {
    const { container, rerender } = render(<LoadingSpinner size="small" />)
    expect(container.querySelector('.spinner.small')).toBeInTheDocument()
    
    rerender(<LoadingSpinner size="large" />)
    expect(container.querySelector('.spinner.large')).toBeInTheDocument()
  })

  it('renders fullscreen mode', () => {
    const { container } = render(<LoadingSpinner fullscreen={true} />)
    expect(container.querySelector('.loading-spinner-fullscreen')).toBeInTheDocument()
  })
})
```

### Frontend Accessibility Test Example

#### Chat.a11y.test.tsx
```typescript
import { describe, it, expect } from 'vitest'
import { render } from '@testing-library/react'
import { axe, toHaveNoViolations } from 'jest-axe'
import Chat from './Chat'

expect.extend(toHaveNoViolations)

describe('Chat Accessibility', () => {
  it('should not have accessibility violations', async () => {
    const mockConversation = {
      id: '1',
      user_id: 'user1',
      title: 'Test Chat',
      personality_name: 'assistant',
      mode: 'single',
      started_at: new Date().toISOString(),
      ended_at: null,
    }

    const { container } = render(
      <Chat
        conversation={mockConversation}
        personality={undefined}
        onEnd={() => {}}
      />
    )

    const results = await axe(container)
    expect(results).toHaveNoViolations()
  })

  it('has proper ARIA labels', () => {
    const mockConversation = {
      id: '1',
      user_id: 'user1',
      title: 'Test Chat',
      personality_name: 'assistant',
      mode: 'single',
      started_at: new Date().toISOString(),
      ended_at: null,
    }

    render(
      <Chat
        conversation={mockConversation}
        personality={undefined}
        onEnd={() => {}}
      />
    )

    expect(screen.getByRole('main')).toHaveAttribute('aria-label', 'Chat conversation')
    expect(screen.getByRole('form')).toHaveAttribute('aria-label', 'Message input form')
  })
})
```

### Backend Unit Test Example

#### test_voices.py
```python
import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_get_voices():
    """Test retrieving voice list"""
    response = client.get("/api/v1/voices/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_create_voice():
    """Test voice upload"""
    # Create a mock audio file
    files = {
        'audio_file': ('test.mp3', b'mock audio data', 'audio/mpeg')
    }
    response = client.post(
        "/api/v1/voices/?name=test_voice",
        files=files
    )
    assert response.status_code == 200
    data = response.json()
    assert 'id' in data
    assert data['name'] == 'test_voice'

def test_get_voice_by_id():
    """Test retrieving specific voice"""
    # First create a voice
    files = {
        'audio_file': ('test.mp3', b'mock audio data', 'audio/mpeg')
    }
    create_response = client.post(
        "/api/v1/voices/?name=test_voice",
        files=files
    )
    voice_id = create_response.json()['id']
    
    # Then retrieve it
    response = client.get(f"/api/v1/voices/{voice_id}")
    assert response.status_code == 200
    assert response.json()['id'] == voice_id

def test_delete_voice():
    """Test voice deletion"""
    # Create a voice
    files = {
        'audio_file': ('test.mp3', b'mock audio data', 'audio/mpeg')
    }
    create_response = client.post(
        "/api/v1/voices/?name=test_voice",
        files=files
    )
    voice_id = create_response.json()['id']
    
    # Delete it
    response = client.delete(f"/api/v1/voices/{voice_id}")
    assert response.status_code == 200
    
    # Verify it's gone
    get_response = client.get(f"/api/v1/voices/{voice_id}")
    assert get_response.status_code == 404

@pytest.mark.asyncio
async def test_voice_validation():
    """Test file type validation"""
    files = {
        'audio_file': ('test.txt', b'not audio', 'text/plain')
    }
    response = client.post(
        "/api/v1/voices/?name=invalid",
        files=files
    )
    assert response.status_code == 400
```

#### test_personalities.py
```python
import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_get_personalities():
    """Test retrieving personality list"""
    response = client.get("/api/v1/personalities")
    assert response.status_code == 200
    personalities = response.json()
    assert isinstance(personalities, list)
    assert len(personalities) > 0

def test_get_personality_by_key():
    """Test retrieving specific personality"""
    response = client.get("/api/v1/personalities/assistant")
    assert response.status_code == 200
    data = response.json()
    assert data['key'] == 'assistant'
    assert 'name' in data
    assert 'traits' in data

def test_create_custom_personality():
    """Test creating custom personality"""
    personality_data = {
        "key": "test_personality",
        "name": "Test Personality",
        "traits": ["friendly", "helpful"],
        "style": "Casual and approachable",
        "background": "A test personality for unit tests"
    }
    
    response = client.post(
        "/api/v1/personalities/",
        json=personality_data
    )
    assert response.status_code == 200
    data = response.json()
    assert data['key'] == 'test_personality'
    assert data['name'] == 'Test Personality'

def test_update_personality():
    """Test updating personality"""
    # Create personality first
    create_data = {
        "key": "update_test",
        "name": "Original Name",
        "traits": ["trait1"],
        "style": "Original style",
        "background": "Original background"
    }
    client.post("/api/v1/personalities/", json=create_data)
    
    # Update it
    update_data = {
        "name": "Updated Name",
        "traits": ["trait1", "trait2"],
        "style": "Updated style",
        "background": "Updated background"
    }
    response = client.put(
        "/api/v1/personalities/update_test",
        json=update_data
    )
    assert response.status_code == 200
    data = response.json()
    assert data['name'] == 'Updated Name'
    assert len(data['traits']) == 2

def test_delete_custom_personality():
    """Test deleting custom personality"""
    # Create personality
    create_data = {
        "key": "delete_test",
        "name": "To Be Deleted",
        "traits": ["trait"],
        "style": "Style",
        "background": "Background"
    }
    client.post("/api/v1/personalities/", json=create_data)
    
    # Delete it
    response = client.delete("/api/v1/personalities/delete_test")
    assert response.status_code == 200
    
    # Verify it's gone
    get_response = client.get("/api/v1/personalities/delete_test")
    assert get_response.status_code == 404

def test_cannot_delete_default_personality():
    """Test that default personalities cannot be deleted"""
    response = client.delete("/api/v1/personalities/assistant")
    assert response.status_code == 400
```

---

## 🎯 Test Coverage Goals

### Priority Areas (Must Test)
```
Component/Module          Target Coverage   Priority
═══════════════════════════════════════════════════════
ErrorMessage              90%+              High
LoadingSpinner            90%+              High
useAudioRecorder hook     80%+              High
API endpoints             80%+              High
Personality CRUD          80%+              High
Voice CRUD                80%+              High
WebSocket connection      70%+              Medium
Chat component            70%+              Medium
Debate logic              60%+              Low
```

### Overall Coverage Target
- **Critical paths:** > 80%
- **Overall project:** > 70%
- **Nice to have:** > 85%

---

## 🚀 Running Tests

### Frontend Tests
```bash
cd frontend

# Run tests in watch mode
npm test

# Run tests once
npm run test:run

# Run with UI
npm run test:ui

# Generate coverage report
npm run test:coverage

# Run specific test file
npm test ErrorMessage.test.tsx

# Run tests matching pattern
npm test -- --grep "accessibility"
```

### Backend Tests
```bash
cd backend
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Run all tests
pytest

# Run with coverage
pytest --cov=. --cov-report=html

# Run specific test file
pytest tests/test_voices.py

# Run specific test
pytest tests/test_voices.py::test_get_voices

# Run with verbose output
pytest -v

# Run only failed tests
pytest --lf
```

---

## 📊 Continuous Integration

### GitHub Actions Example
```yaml
# .github/workflows/test.yml
name: Tests

on: [push, pull_request]

jobs:
  frontend-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-node@v3
        with:
          node-version: '18'
      - run: cd frontend && npm install
      - run: cd frontend && npm run test:run
      - run: cd frontend && npm run test:coverage
      
  backend-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - run: cd backend && pip install -r requirements.txt
      - run: cd backend && pytest --cov
```

---

## 🔍 Test Best Practices

### Do's ✅
- **Test behavior, not implementation**
- **Write descriptive test names**
- **Use meaningful assertions**
- **Mock external dependencies**
- **Test edge cases and error states**
- **Keep tests independent**
- **Use setup/teardown appropriately**

### Don'ts ❌
- **Don't test framework code**
- **Don't test third-party libraries**
- **Don't make tests dependent on each other**
- **Don't use production data in tests**
- **Don't skip cleanup**
- **Don't test everything (focus on critical paths)**

---

## 📚 Testing Resources

### Documentation
- [Vitest Documentation](https://vitest.dev/)
- [React Testing Library](https://testing-library.com/react)
- [pytest Documentation](https://docs.pytest.org/)
- [jest-axe](https://github.com/nickcolley/jest-axe)

### Learning Resources
- [Testing JavaScript (Kent C. Dodds)](https://testingjavascript.com/)
- [Python Testing with pytest](https://pragprog.com/titles/bopytest/)
- [Testing Trophy](https://kentcdodds.com/blog/the-testing-trophy-and-testing-classifications)

---

## 🎯 Next Steps

### Phase 1: Setup (Recommended)
1. Install Vitest and testing libraries
2. Create test configuration files
3. Write first unit tests (ErrorMessage, LoadingSpinner)
4. Set up coverage reporting

### Phase 2: Critical Path Testing
1. Test all CRUD operations
2. Test API endpoints
3. Test useAudioRecorder hook
4. Test accessibility with jest-axe

### Phase 3: Integration Testing
1. Test component interactions
2. Test WebSocket connection
3. Test file uploads
4. Test chat flow

### Phase 4: Automation (Optional)
1. Set up GitHub Actions
2. Add pre-commit hooks
3. Configure coverage thresholds
4. Add badge to README

---

**Testing Status:** 📋 Documentation Complete, Ready for Implementation  
**Coverage Goal:** > 70% overall, > 80% critical paths  
**Priority:** High (Recommended for production)

🧪 **Testing makes Echo Chamber reliable and maintainable!**
