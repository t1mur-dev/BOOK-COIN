import 'package:flutter/material.dart';

class BookListScreen extends StatelessWidget {
  const BookListScreen({super.key, required this.books});
  final List<Map<String, dynamic>> books;
  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: const Text('BookCoin — Kitoblar')),
    body: ListView.builder(itemCount: books.length, itemBuilder: (context, index) {
      final book = books[index];
      return ListTile(leading: const Icon(Icons.menu_book),
        title: Text(book['title']?.toString() ?? ''),
        subtitle: Text(book['author']?.toString() ?? ''),
        trailing: const Icon(Icons.chevron_right));
    }),
  );
}

class WalletScreen extends StatelessWidget {
  const WalletScreen({super.key, required this.balance});
  final String balance;
  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: const Text('BookCoin hamyonim')),
    body: Center(child: Column(mainAxisSize: MainAxisSize.min, children: [
      const Icon(Icons.account_balance_wallet, size: 56),
      const SizedBox(height: 12), Text(balance, style: Theme.of(context).textTheme.headlineLarge),
      const Text('Mavjud BookCoin balansi'),
    ])),
  );
}

/// Student-facing learning hub for cinema, lectures and practical assignments.
class LearningHubScreen extends StatefulWidget {
  const LearningHubScreen({super.key, required this.api, required this.userId});
  final dynamic api; // BookCoinApi instance; kept dynamic to avoid circular imports.
  final int userId;
  @override
  State<LearningHubScreen> createState() => _LearningHubScreenState();
}

class _LearningHubScreenState extends State<LearningHubScreen> with SingleTickerProviderStateMixin {
  late final TabController tabs = TabController(length: 2, vsync: this);
  Future<List<dynamic>>? mediaFuture;
  Future<List<dynamic>>? practiceFuture;
  @override
  void initState() {
    super.initState();
    mediaFuture = widget.api.getMedia();
    practiceFuture = widget.api.getPracticeTasks();
  }
  @override
  void dispose() { tabs.dispose(); super.dispose(); }

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: const Text('BookCoin — O‘rganish markazi'), bottom: TabBar(controller: tabs, tabs: const [
      Tab(icon: Icon(Icons.movie_outlined), text: 'Kino & video'),
      Tab(icon: Icon(Icons.assignment_outlined), text: 'Amaliyot'),
    ])),
    body: TabBarView(controller: tabs, children: [
      FutureBuilder<List<dynamic>>(future: mediaFuture, builder: (context, snap) {
        if (snap.connectionState == ConnectionState.waiting) return const Center(child: CircularProgressIndicator());
        if (snap.hasError) return Center(child: Text('Materiallarni olishda xatolik: ${snap.error}'));
        final items = snap.data ?? [];
        if (items.isEmpty) return const Center(child: Text('Hozircha kino va videomateriallar qo‘shilmagan.'));
        return ListView.builder(itemCount: items.length, itemBuilder: (context, i) {
          final item = items[i] as Map<String, dynamic>;
          final kind = item['media_type']?.toString() ?? 'video';
          return Card(margin: const EdgeInsets.symmetric(horizontal: 12, vertical: 6), child: ListTile(
            leading: Icon(kind == 'film' ? Icons.local_movies : Icons.play_circle_outline, size: 34),
            title: Text(item['title']?.toString() ?? ''),
            subtitle: Text('${item['category'] ?? ''} · ${item['description'] ?? ''}'),
            trailing: const Icon(Icons.open_in_new),
            onTap: () => ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Material havolasi API katalogida mavjud. Tashqi player integratsiyasi keyingi bosqichda.'))),
          ));
        });
      }),
      FutureBuilder<List<dynamic>>(future: practiceFuture, builder: (context, snap) {
        if (snap.connectionState == ConnectionState.waiting) return const Center(child: CircularProgressIndicator());
        if (snap.hasError) return Center(child: Text('Topshiriqlarni olishda xatolik: ${snap.error}'));
        final items = snap.data ?? [];
        if (items.isEmpty) return const Center(child: Text('Hozircha amaliy topshiriqlar yo‘q.'));
        return ListView.builder(itemCount: items.length, itemBuilder: (context, i) {
          final item = items[i] as Map<String, dynamic>;
          return Card(margin: const EdgeInsets.symmetric(horizontal: 12, vertical: 6), child: ListTile(
            leading: const Icon(Icons.school_outlined, size: 32),
            title: Text(item['title']?.toString() ?? ''),
            subtitle: Text('${item['field'] ?? ''}\n${item['description'] ?? ''}'),
            isThreeLine: true,
          ));
        });
      }),
    ]),
  );
}
