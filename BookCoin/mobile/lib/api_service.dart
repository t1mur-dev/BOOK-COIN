import 'dart:convert';
import 'package:http/http.dart' as http;

/// Minimal API client. Set the correct backend URL for emulator/device use.
class BookCoinApi {
  BookCoinApi({required this.baseUrl});
  final String baseUrl;

  Future<List<dynamic>> getBooks() async {
    final response = await http.get(Uri.parse('$baseUrl/books'));
    if (response.statusCode != 200) throw Exception('Kitoblarni yuklab bo‘lmadi');
    return jsonDecode(response.body) as List<dynamic>;
  }

  Future<Map<String, dynamic>> getBalance(int userId) async {
    final response = await http.get(Uri.parse('$baseUrl/me/coins?user_id=$userId'));
    if (response.statusCode != 200) throw Exception('Coin balansini yuklab bo‘lmadi');
    return jsonDecode(response.body) as Map<String, dynamic>;
  }

  Future<Map<String, dynamic>> startReading(int userId, int bookId) async {
    final response = await http.post(Uri.parse('$baseUrl/readings'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({'user_id': userId, 'book_id': bookId}));
    if (response.statusCode != 201) throw Exception('O‘qishni boshlashda xatolik: ${response.body}');
    return jsonDecode(response.body) as Map<String, dynamic>;
  }
}

extension BookCoinLearningApi on BookCoinApi {
  Future<List<dynamic>> getMedia({String? type}) async {
    final uri = Uri.parse('$baseUrl/media').replace(queryParameters: type == null ? null : {'media_type': type});
    final response = await http.get(uri);
    if (response.statusCode != 200) throw Exception('Videomateriallarni yuklab bo‘lmadi');
    return jsonDecode(response.body) as List<dynamic>;
  }

  Future<List<dynamic>> getPracticeTasks({String? field}) async {
    final uri = Uri.parse('$baseUrl/practice/catalogue').replace(queryParameters: field == null ? null : {'field': field});
    final response = await http.get(uri);
    if (response.statusCode != 200) throw Exception('Amaliy topshiriqlarni yuklab bo‘lmadi');
    return jsonDecode(response.body) as List<dynamic>;
  }

  Future<Map<String, dynamic>> submitPractice(int taskId, int userId, String answer, {String evidenceUrl = ''}) async {
    final response = await http.post(Uri.parse('$baseUrl/practice/tasks/$taskId/submissions'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({'user_id': userId, 'answer_text': answer, 'evidence_url': evidenceUrl}));
    if (response.statusCode != 201) throw Exception('Topshiriq yuborilmadi: ${response.body}');
    return jsonDecode(response.body) as Map<String, dynamic>;
  }
}
