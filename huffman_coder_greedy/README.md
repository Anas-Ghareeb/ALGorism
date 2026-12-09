# Huffman Coder (Greedy)

ضغط وفك ضغط ملفات بخوارزمية Huffman باستخدام min-heap (`heapq`). مفيش مكتبات خارجية.

```bash
python huffman_coder.py demo                                   # مثال الكتاب (224 bit)
python huffman_coder.py analyze    sample_input.txt            # جدول الأكواد + الإحصائيات
python huffman_coder.py compress   sample_input.txt out.huf
python huffman_coder.py decompress out.huf restored.txt
python -m unittest -v                                          # 10 اختبارات
```

**القاعدة الـ Greedy:** ادمج أقل رمزين تكرارًا كل مرة (EXTRACT-MIN مرتين ثم INSERT). الزمن O(n log n).
