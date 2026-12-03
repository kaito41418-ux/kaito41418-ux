#include <cstdint>
#include <iostream>
#include <optional>

std::optional<std::uint64_t> ceil_div(std::uint64_t n, std::uint64_t d) {
    if (d == 0) {
        return std::nullopt;
    }
    return n / d + (n % d != 0);
}

int main() {
    std::uint64_t n;
    std::uint64_t d;
    while (std::cin >> n >> d) {
        if (auto answer = ceil_div(n, d)) {
            std::cout << *answer << '\n';
        } else {
            std::cout << "undefined\n";
        }
    }
}
