import 'package:flutter/material.dart';
import 'package:webview_flutter/webview_flutter.dart';
import 'package:connectivity_plus/connectivity_plus.dart';
import '../config.dart';
import '../widgets/no_connection_widget.dart';
import '../widgets/loading_widget.dart';

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  late WebViewController _controller;
  bool _isLoading = true;
  bool _hasError = false;
  bool _isConnected = true;
  int _currentNavIndex = 0;

  final List<_NavPage> _pages = [
    _NavPage('Intraday', Icons.trending_up, ''),
    _NavPage('Long Term', Icons.analytics, ''),
    _NavPage('Charts', Icons.candlestick_chart, ''),
    _NavPage('Patterns', Icons.pattern, ''),
    _NavPage('Orders', Icons.receipt_long, ''),
  ];

  @override
  void initState() {
    super.initState();
    _checkConnectivity();
    _initWebView();
  }

  Future<void> _checkConnectivity() async {
    final result = await Connectivity().checkConnectivity();
    setState(() {
      _isConnected = !result.contains(ConnectivityResult.none);
    });

    Connectivity().onConnectivityChanged.listen((result) {
      final connected = !result.contains(ConnectivityResult.none);
      if (connected && !_isConnected) {
        _reload();
      }
      setState(() {
        _isConnected = connected;
      });
    });
  }

  void _initWebView() {
    _controller = WebViewController()
      ..setJavaScriptMode(JavaScriptMode.unrestricted)
      ..setBackgroundColor(const Color(0xFF0f0f1a))
      ..setNavigationDelegate(
        NavigationDelegate(
          onPageStarted: (_) {
            setState(() {
              _isLoading = true;
              _hasError = false;
            });
          },
          onPageFinished: (_) {
            setState(() => _isLoading = false);
            _injectMobileStyles();
          },
          onWebResourceError: (error) {
            setState(() {
              _isLoading = false;
              _hasError = true;
            });
          },
        ),
      )
      ..loadRequest(Uri.parse(AppConfig.streamlitUrl));
  }

  Future<void> _injectMobileStyles() async {
    await _controller.runJavaScript('''
      (function() {
        var style = document.createElement('style');
        style.textContent = `
          /* Hide Streamlit hamburger menu and footer for cleaner mobile look */
          #MainMenu { display: none !important; }
          footer { display: none !important; }
          header[data-testid="stHeader"] { display: none !important; }

          /* Improve mobile spacing */
          .block-container {
            padding-top: 1rem !important;
            padding-left: 0.5rem !important;
            padding-right: 0.5rem !important;
          }

          /* Make sidebar overlay on mobile */
          [data-testid="stSidebar"] {
            z-index: 9999 !important;
          }
        `;
        document.head.appendChild(style);
      })();
    ''');
  }

  Future<void> _reload() async {
    setState(() {
      _isLoading = true;
      _hasError = false;
    });
    await _controller.reload();
  }

  void _navigateToPage(int index) {
    setState(() => _currentNavIndex = index);
    // Use JavaScript to click the corresponding Streamlit radio button
    _controller.runJavaScript('''
      (function() {
        var labels = document.querySelectorAll('[data-testid="stSidebar"] label');
        if (labels.length > $index) {
          labels[$index].click();
        }
      })();
    ''');
  }

  @override
  Widget build(BuildContext context) {
    if (!_isConnected) {
      return Scaffold(
        backgroundColor: const Color(0xFF0f0f1a),
        body: NoConnectionWidget(onRetry: _checkConnectivity),
      );
    }

    return Scaffold(
      backgroundColor: const Color(0xFF0f0f1a),
      appBar: AppBar(
        backgroundColor: const Color(0xFF1a1a2e),
        title: const Row(
          children: [
            Text('📈 ', style: TextStyle(fontSize: 20)),
            Text(
              AppConfig.appName,
              style: TextStyle(
                fontWeight: FontWeight.bold,
                fontSize: 18,
              ),
            ),
          ],
        ),
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: _reload,
            tooltip: 'Refresh',
          ),
        ],
      ),
      body: Stack(
        children: [
          if (_hasError)
            _buildErrorView()
          else
            WebViewWidget(controller: _controller),
          if (_isLoading) const LoadingWidget(),
        ],
      ),
      bottomNavigationBar: AppConfig.showBottomNav
          ? BottomNavigationBar(
              currentIndex: _currentNavIndex,
              onTap: _navigateToPage,
              type: BottomNavigationBarType.fixed,
              backgroundColor: const Color(0xFF1a1a2e),
              selectedItemColor: const Color(0xFF00CC96),
              unselectedItemColor: Colors.grey,
              selectedFontSize: 11,
              unselectedFontSize: 10,
              items: _pages
                  .map((p) => BottomNavigationBarItem(
                        icon: Icon(p.icon),
                        label: p.label,
                      ))
                  .toList(),
            )
          : null,
    );
  }

  Widget _buildErrorView() {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(32),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            const Icon(Icons.cloud_off, size: 64, color: Colors.grey),
            const SizedBox(height: 16),
            const Text(
              'Cannot reach TradeApp server',
              style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 8),
            Text(
              'Make sure the Streamlit server is running at:\n${AppConfig.streamlitUrl}',
              textAlign: TextAlign.center,
              style: const TextStyle(color: Colors.grey),
            ),
            const SizedBox(height: 24),
            ElevatedButton.icon(
              onPressed: _reload,
              icon: const Icon(Icons.refresh),
              label: const Text('Retry'),
              style: ElevatedButton.styleFrom(
                backgroundColor: const Color(0xFF00CC96),
                foregroundColor: Colors.black,
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _NavPage {
  final String label;
  final IconData icon;
  final String path;
  const _NavPage(this.label, this.icon, this.path);
}
