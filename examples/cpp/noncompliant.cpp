#ifndef NONCOMPLIANT_CPP
#define NONCOMPLIANT_CPP

#include <cstddef>

namespace demo {

    void demonstrate()
    {
        int *pointer = NULL;
        auto text = reinterpret_cast<char *>(pointer);
        (void)text;
        goto destination;
destination:
        return;
    }

}

auto main() -> int
{
    demo::demonstrate();
    return 0;
}

#endif
