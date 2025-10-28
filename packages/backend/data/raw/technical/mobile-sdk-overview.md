# Mobile SDK Overview

## Introduction

Our Mobile SDKs allow you to integrate Customer Service AI into your iOS and Android apps with just a few lines of code.

**Features:**
- Native chat UI components
- Streaming responses
- Session management
- Offline support
- Customizable theming
- Analytics tracking

## Platform Support

### iOS
- **Minimum:** iOS 13+
- **Language:** Swift 5.5+
- **Package Manager:** CocoaPods, SPM
- **Size:** ~2.5 MB

### Android
- **Minimum:** Android 21 (Lollipop 5.0)+
- **Language:** Kotlin 1.8+
- **Package Manager:** Gradle
- **Size:** ~3.1 MB

## Installation

### iOS (Swift Package Manager)

**Add package dependency:**
```swift
dependencies: [
    .package(url: "https://github.com/example/csai-ios-sdk", from: "1.0.0")
]
```

**Import in your app:**
```swift
import CustomerServiceAI
```

### Android (Gradle)

**Add to build.gradle:**
```gradle
dependencies {
    implementation 'com.example:csai-android-sdk:1.0.0'
}
```

**Import in your app:**
```kotlin
import com.example.csai.CSAI
```

## Quick Start

### iOS

```swift
import CustomerServiceAI

class ViewController: UIViewController {
    override func viewDidLoad() {
        super.viewDidLoad()
        
        // Initialize SDK
        CSAI.configure(apiKey: "YOUR_API_KEY")
        
        // Present chat interface
        let chatVC = CSAIChatViewController()
        present(chatVC, animated: true)
    }
}
```

### Android

```kotlin
import com.example.csai.CSAI
import com.example.csai.ui.ChatActivity

class MainActivity : AppCompatActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        
        // Initialize SDK
        CSAI.configure(this, "YOUR_API_KEY")
        
        // Launch chat
        startActivity(Intent(this, ChatActivity::class.java))
    }
}
```

## Configuration

### Basic Configuration

**iOS:**
```swift
CSAI.configure(
    apiKey: "YOUR_API_KEY",
    baseURL: "https://api.platform.example.com",
    logLevel: .debug
)
```

**Android:**
```kotlin
CSAI.configure(
    context = this,
    apiKey = "YOUR_API_KEY",
    baseURL = "https://api.platform.example.com",
    logLevel = LogLevel.DEBUG
)
```

### Advanced Configuration

**iOS:**
```swift
let config = CSAIConfiguration(
    apiKey: "YOUR_API_KEY",
    sessionTimeout: 1800, // 30 minutes
    enableAnalytics: true,
    enableOfflineMode: true,
    maxMessageLength: 2000,
    theme: .light
)

CSAI.configure(with: config)
```

**Android:**
```kotlin
val config = CSAIConfiguration(
    apiKey = "YOUR_API_KEY",
    sessionTimeout = 1800,
    enableAnalytics = true,
    enableOfflineMode = true,
    maxMessageLength = 2000,
    theme = Theme.LIGHT
)

CSAI.configure(this, config)
```

## Chat Interface

### Using Built-In UI

**iOS:**
```swift
let chatVC = CSAIChatViewController()
chatVC.delegate = self
navigationController?.pushViewController(chatVC, animated: true)
```

**Android:**
```kotlin
val intent = Intent(this, ChatActivity::class.java)
startActivity(intent)
```

### Custom UI

**iOS:**
```swift
import CustomerServiceAI

class CustomChatViewController: UIViewController {
    let chatManager = CSAIChatManager()
    
    func sendMessage(_ text: String) {
        chatManager.sendMessage(text) { result in
            switch result {
            case .success(let response):
                // Handle streaming tokens
                for await token in response.stream {
                    self.appendToUI(token)
                }
            case .failure(let error):
                self.showError(error)
            }
        }
    }
}
```

**Android:**
```kotlin
import com.example.csai.ChatManager

class CustomChatActivity : AppCompatActivity() {
    private val chatManager = ChatManager()
    
    fun sendMessage(text: String) {
        chatManager.sendMessage(text)
            .onEach { token ->
                // Update UI with each token
                appendToUI(token)
            }
            .catch { error ->
                showError(error)
            }
            .launchIn(lifecycleScope)
    }
}
```

## Customization

### Theming

**iOS:**
```swift
let theme = CSAITheme(
    primaryColor: .systemBlue,
    backgroundColor: .systemBackground,
    userMessageColor: .systemBlue,
    aiMessageColor: .systemGray6,
    font: .systemFont(ofSize: 16),
    cornerRadius: 12
)

CSAI.setTheme(theme)
```

**Android:**
```kotlin
val theme = CSAITheme(
    primaryColor = Color.Blue,
    backgroundColor = Color.White,
    userMessageColor = Color.Blue,
    aiMessageColor = Color.LightGray,
    font = Typography.body1,
    cornerRadius = 12.dp
)

CSAI.setTheme(theme)
```

### Localization

**Supported Languages:**
- English (default)
- Spanish
- French
- German
- Japanese
- Chinese (Simplified)

**iOS:**
```swift
CSAI.setLanguage(.spanish)
```

**Android:**
```kotlin
CSAI.setLanguage(Language.SPANISH)
```

## Session Management

### Creating Sessions

**iOS:**
```swift
let session = CSAI.createSession()
print("Session ID: \(session.id)")
```

**Android:**
```kotlin
val session = CSAI.createSession()
Log.d("CSAI", "Session ID: ${session.id}")
```

### Resuming Sessions

**iOS:**
```swift
CSAI.resumeSession(sessionId: "sess_abc123")
```

**Android:**
```kotlin
CSAI.resumeSession("sess_abc123")
```

### Ending Sessions

**iOS:**
```swift
CSAI.endSession()
```

**Android:**
```kotlin
CSAI.endSession()
```

## Offline Support

Enable offline mode to queue messages when network unavailable:

**iOS:**
```swift
CSAI.enableOfflineMode(true)

// Messages queued automatically
// Sent when connection restored
```

**Android:**
```kotlin
CSAI.enableOfflineMode(true)

// Messages queued automatically
// Sent when connection restored
```

## Analytics

Track chat events:

**iOS:**
```swift
CSAI.Analytics.trackEvent("chat_opened")
CSAI.Analytics.trackEvent("message_sent", properties: [
    "agent": "billing",
    "message_length": 42
])
```

**Android:**
```kotlin
CSAI.Analytics.trackEvent("chat_opened")
CSAI.Analytics.trackEvent("message_sent", mapOf(
    "agent" to "billing",
    "message_length" to 42
))
```

## Error Handling

**iOS:**
```swift
chatManager.sendMessage(text) { result in
    switch result {
    case .success(let response):
        // Handle success
        break
    case .failure(let error):
        switch error {
        case .networkError:
            showAlert("Network error. Check connection.")
        case .authenticationError:
            showAlert("Invalid API key.")
        case .rateLimitExceeded:
            showAlert("Too many requests. Try again later.")
        default:
            showAlert("An error occurred.")
        }
    }
}
```

**Android:**
```kotlin
try {
    chatManager.sendMessage(text)
        .collect { token -> /* ... */ }
} catch (e: CSAIException) {
    when (e) {
        is NetworkException -> showSnackbar("Network error")
        is AuthenticationException -> showSnackbar("Invalid API key")
        is RateLimitException -> showSnackbar("Too many requests")
        else -> showSnackbar("An error occurred")
    }
}
```

## Testing

### Test Mode

Use test API keys for development:

```swift
// iOS
CSAI.configure(apiKey: "sk_test_xyz123")
```

```kotlin
// Android
CSAI.configure(this, "sk_test_xyz123")
```

### Mock Mode

Test UI without API calls:

```swift
// iOS
CSAI.enableMockMode(true)
```

```kotlin
// Android
CSAI.enableMockMode(true)
```

## Requirements and Compatibility

### iOS
- Xcode 13+
- Swift 5.5+
- iOS 13+ deployment target

### Android
- Android Studio 2021.1+
- Kotlin 1.8+
- Gradle 7.0+
- minSdkVersion 21

## Release Notes

**v1.0.0** (Current)
- Initial release
- Chat UI components
- Streaming support
- Session management
- Offline mode
- Analytics

**Roadmap:**
- Push notifications (v1.1)
- Voice input (v1.2)
- File attachments (v1.3)

## Support

**Documentation:**
- iOS: https://docs.platform.example.com/sdk/ios
- Android: https://docs.platform.example.com/sdk/android

**GitHub:**
- iOS: https://github.com/example/csai-ios-sdk
- Android: https://github.com/example/csai-android-sdk

**Support:**
- Email: mobile-sdk@example.com
- Issues: GitHub Issues
- Slack: #mobile-sdk channel

## License

MIT License - See LICENSE file in repository

