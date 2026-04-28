def word_count(text):
    words = text.split()
    freq = {}
    for word in words:
        word = word.lower().strip('.,!?')
        freq[word] = freq.get(word, 0) + 1
    return freq

text = "the quick brown fox jumps over the lazy dog the fox"
print(word_count(text))
