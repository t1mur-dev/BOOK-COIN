class BookItem {
  const BookItem({required this.id, required this.title, required this.author,
    this.description = '', this.category = 'General'});
  final int id;
  final String title;
  final String author;
  final String description;
  final String category;

  factory BookItem.fromJson(Map<String, dynamic> json) => BookItem(
    id: json['id'] as int,
    title: json['title'] as String? ?? '',
    author: json['author'] as String? ?? '',
    description: json['description'] as String? ?? '',
    category: json['category'] as String? ?? 'General',
  );
}
