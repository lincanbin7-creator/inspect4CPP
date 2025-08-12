#include <QtTest/QtTest>

class TestQtExample : public QObject {
    Q_OBJECT
private slots:
    void testCase1() {
        QVERIFY(1 + 1 == 2);
    }
};

QTEST_MAIN(TestQtExample)
#include "qt_test.moc"
