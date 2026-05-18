class AppConfig {
  static const String appName = 'TradeApp';
  static const String appVersion = '1.0.0';

  // Change this to your deployed Streamlit URL
  // For local development, use your machine's IP (not localhost) so the phone can reach it
  // Example: 'http://192.168.1.100:8501'
  // For production, deploy Streamlit and use the public URL
  static const String streamlitUrl = 'http://10.207.35.68:8501';

  // Fallback URL if primary fails
  static const String fallbackUrl = 'http://localhost:8501';

  // Connection timeout in seconds
  static const int connectionTimeout = 15;

  // Enable pull-to-refresh
  static const bool enablePullToRefresh = true;

  // Show bottom navigation bar with quick links
  static const bool showBottomNav = true;
}
