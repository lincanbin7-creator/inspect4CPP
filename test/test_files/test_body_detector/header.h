// header.h

#pragma once

// Function declaration (will be ignored if no definition)
double declaredFunction(double x);

// Function definition inside header (should be detected)
inline double headerOnlyFunction(double x) {
    return x * 2;
}