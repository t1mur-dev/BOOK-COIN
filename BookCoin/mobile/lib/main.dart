import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'api_service.dart';
import 'screens.dart';

const apiBaseUrl = 'http://10.0.2.2:8000'; // Android emulator; change for a physical device.
const demoUserId = 1; // Replace with the authenticated student's ID after login is implemented.

void main() => runApp(const BookCoinApp());

class BookCoinApp extends StatelessWidget {
  const BookCoinApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'BookCoin',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: const Color(0xFF374151)),
        useMaterial3: true,
      ),
      home: const HomePage(),
    );
  }
}

class HomePage extends StatefulWidget {
  const HomePage({super.key});
  @override
  State<HomePage> createState() => _HomePageState();
}

class _HomePageState extends State<HomePage> {
  String status = 'API holati tekshirilmagan';
  List<dynamic> books = [];
  bool loading = false;

  Future<void> checkApi() async {
    setState(() { loading = true; });
    try {
      final response = await http.get(Uri.parse('$apiBaseUrl/health'));
      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        setState(() { status = 'API ishlayapti: ${data['status']}'; });
      } else {
        setState(() { status = 'API javobi: ${response.statusCode}'; });
      }
    } catch (_) {
      setState(() { status = 'API bilan bog‘lanib bo‘lmadi. Serverni tekshiring.'; });
    } finally {
      setState(() { loading = false; });
    }
  }

  Future<void> loadBooks() async {
    setState(() { loading = true; });
    try {
      final response = await http.get(Uri.parse('$apiBaseUrl/books'));
      if (response.statusCode == 200) {
        setState(() { books = jsonDecode(response.body) as List<dynamic>; });
      } else {
        setState(() { status = 'Kitoblar yuklanmadi: ${response.statusCode}'; });
      }
    } catch (_) {
      setState(() { status = 'Kitoblarni olish uchun API ishlayotganini tekshiring.'; });
    } finally {
      setState(() { loading = false; });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('BookCoin'), centerTitle: true),
      body: RefreshIndicator(
        onRefresh: loadBooks,
        child: ListView(
          padding: const EdgeInsets.all(20),
          children: [
            Card(
              child: Padding(
                padding: const EdgeInsets.all(20),
                child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  const Icon(Icons.menu_book_rounded, size: 42),
                  const SizedBox(height: 12),
                  const Text('O‘qi. Tahlil qil. Bilimingni ulash.', style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold)),
                  const SizedBox(height: 8),
                  const Text('Kitob o‘qish, taqriz yozish, video o‘rganish va amaliy topshiriqlar orqali bilim portfelingni rivojlantir.'),
                  const SizedBox(height: 12),
                  FilledButton.icon(onPressed: () { Navigator.of(context).push(MaterialPageRoute(builder: (_) => LearningHubScreen(api: BookCoinApi(baseUrl: apiBaseUrl), userId: demoUserId))); }, icon: const Icon(Icons.school), label: const Text('Kino, video va amaliyot markazi')),
                  const SizedBox(height: 12),
                  Text(status),
                  const SizedBox(height: 8),
                  Wrap(spacing: 8, children: [
                    FilledButton(onPressed: loading ? null : checkApi, child: const Text('API tekshirish')),
                    OutlinedButton(onPressed: loading ? null : loadBooks, child: const Text('Kitoblarni yuklash')),
                  ]),
                ]),
              ),
            ),
            const SizedBox(height: 18),
            const Text('Kitoblar', style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold)),
            const SizedBox(height: 8),
            if (loading) const Center(child: CircularProgressIndicator()),
            if (!loading && books.isEmpty)
              const Card(child: Padding(padding: EdgeInsets.all(16), child: Text('Hozircha kitoblar ko‘rsatilmagan. API ishlagach “Kitoblarni yuklash”ni bosing.'))),
            ...books.map((book) => Card(
              child: ListTile(
                leading: const Icon(Icons.book_outlined),
                title: Text(book['title']?.toString() ?? 'Nomsiz kitob'),
                subtitle: Text(book['author']?.toString() ?? ''),
              ),
            )),
          ],
        ),
      ),
    );
  }
}
