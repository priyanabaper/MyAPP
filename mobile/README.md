# TradeApp Mobile (Flutter)

A native iOS & Android wrapper for TradeApp using Flutter WebView.

## Architecture

The mobile app wraps the existing Streamlit web app in a native WebView shell, providing:
- Native app icon and splash screen
- Bottom navigation bar for quick page switching
- Offline detection with retry
- Mobile-optimized CSS injection (hides Streamlit chrome)
- Pull-to-refresh support

## Prerequisites

1. **Flutter SDK** (3.2.0+): https://docs.flutter.dev/get-started/install
2. **Streamlit server** running and accessible from your phone/emulator

## Setup

```bash
cd mobile

# Install dependencies
flutter pub get

# Verify setup
flutter doctor
```

## Configuration

Edit `lib/config.dart` to set your Streamlit server URL:

```dart
static const String streamlitUrl = 'http://YOUR_IP:8501';
```

**Important:** Use your machine's local IP (not `localhost`) so the phone can reach it. Find it with:
- Windows: `ipconfig` (look for IPv4 Address)
- Mac/Linux: `ifconfig` or `ip addr`

## Running

### Development (with hot reload)

```bash
# Android emulator or connected device
flutter run

# iOS simulator (Mac only)
flutter run -d ios

# Specific device
flutter devices          # list available devices
flutter run -d <device>
```

### Build Release APK (Android)

```bash
flutter build apk --release
# Output: build/app/outputs/flutter-apk/app-release.apk
```

### Build Release AAB (Android - Play Store)

```bash
flutter build appbundle --release
# Output: build/app/outputs/bundle/release/app-release.aab
```

### Build iOS (Mac only)

```bash
flutter build ios --release
# Then open ios/Runner.xcworkspace in Xcode to archive and distribute
```

## Deploying the Streamlit Backend

For the mobile app to work outside your local network, deploy the Streamlit app:

### Option 1: Streamlit Cloud (Free)
1. Push the TradeApp code to GitHub
2. Go to https://share.streamlit.io
3. Deploy from your repo
4. Update `config.dart` with the public URL

### Option 2: Self-hosted (VPS/Cloud)
```bash
# On your server
pip install -r requirements.txt
streamlit run app.py --server.port 8501 --server.headless true
```
Then update `config.dart` with `http://your-server-ip:8501`

### Option 3: Railway / Render / Fly.io
Add a `Procfile`:
```
web: streamlit run app.py --server.port $PORT --server.headless true
```

## Project Structure

```
mobile/
  lib/
    main.dart              # App entry point
    config.dart            # Server URL and app settings
    screens/
      home_screen.dart     # Main WebView + navigation
    widgets/
      loading_widget.dart  # Loading spinner overlay
      no_connection_widget.dart  # Offline state UI
  android/                 # Android platform files
  ios/                     # iOS platform files
  assets/                  # App icons, splash images
  pubspec.yaml             # Flutter dependencies
```

## Customization

- **App colors**: Edit theme in `lib/main.dart`
- **Bottom nav items**: Edit `_pages` list in `home_screen.dart`
- **Injected CSS**: Edit `_injectMobileStyles()` in `home_screen.dart`
- **Splash screen**: Replace `assets/splash_logo.png` and run `flutter pub run flutter_native_splash:create`

## Troubleshooting

| Issue | Fix |
|-------|-----|
| White screen | Check `streamlitUrl` in config.dart is reachable |
| "Cannot reach server" | Ensure phone and PC are on same network |
| Android cleartext error | Already handled via `usesCleartextTraffic="true"` in AndroidManifest |
| iOS ATS error | Already handled via `NSAllowsArbitraryLoads` in Info.plist |
| Slow first load | Normal - Streamlit cold starts take a few seconds |
