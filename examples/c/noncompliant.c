#ifndef NONCOMPLIANT_C
#define NONCOMPLIANT_C

#include <stdlib.h>

static void demonstrate(void)
{
    int value = 012;
    void *allocated;

    value = (value++, 2);
    allocated = malloc(4);
    goto destination;
destination:
    free(allocated);
    (void)value;
    return;
}

int main(void)
{
    demonstrate();
    return 0;
}

#endif
