// A template class should be detected and marked as template

template <typename T, int N>
class Buffer {
public:
    Buffer();

    void fill(const T &value);
    T get(int index) const;

private:
    T data_[N];
};