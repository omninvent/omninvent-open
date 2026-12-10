#include <unity.h>
#include "frame_logic.h"

using namespace core;

void setUp() {}
void tearDown() {}

void test_decode_expander() {
    // P0 high (motion), P1 high (button released)
    Inputs a = decodeExpander(0xFF, 0, 1);
    TEST_ASSERT_TRUE(a.motion);
    TEST_ASSERT_FALSE(a.buttonPressed);
    // P0 low (no motion), P1 low (button pressed)
    Inputs b = decodeExpander(0xFC, 0, 1);
    TEST_ASSERT_FALSE(b.motion);
    TEST_ASSERT_TRUE(b.buttonPressed);
}

void test_screen_turns_off_after_idle_and_back_on() {
    ScreenTimer t(300000);  // 5 minutes
    TEST_ASSERT_TRUE(t.update(0, true));
    TEST_ASSERT_TRUE(t.update(299999, false));
    TEST_ASSERT_FALSE(t.update(300000, false));
    TEST_ASSERT_TRUE(t.update(400000, true));
}

void test_screen_timer_survives_millis_wrap() {
    ScreenTimer t(1000);
    TEST_ASSERT_TRUE(t.update(0xFFFFFF00u, true));
    TEST_ASSERT_TRUE(t.update(0x00000100u, false));   // 512 ms later, wrapped
    TEST_ASSERT_FALSE(t.update(0x00000400u, false));  // 1280 ms later
}

void test_button_short_and_long_press() {
    Button b(30, 3000);
    TEST_ASSERT_EQUAL(ButtonEvent::None, b.update(0, true));
    TEST_ASSERT_EQUAL(ButtonEvent::None, b.update(10, false));   // bounce
    TEST_ASSERT_EQUAL(ButtonEvent::None, b.update(20, true));
    TEST_ASSERT_EQUAL(ButtonEvent::None, b.update(60, true));    // stable press
    TEST_ASSERT_EQUAL(ButtonEvent::None, b.update(200, false));
    TEST_ASSERT_EQUAL(ButtonEvent::ShortPress, b.update(240, false));
    // long press fires once while held, no short press on release
    TEST_ASSERT_EQUAL(ButtonEvent::None, b.update(1000, true));
    TEST_ASSERT_EQUAL(ButtonEvent::None, b.update(1040, true));
    TEST_ASSERT_EQUAL(ButtonEvent::LongPress, b.update(4040, true));
    TEST_ASSERT_EQUAL(ButtonEvent::None, b.update(5000, true));
    TEST_ASSERT_EQUAL(ButtonEvent::None, b.update(5100, false));
    TEST_ASSERT_EQUAL(ButtonEvent::None, b.update(5200, false));
}

void test_next_clip_loops() {
    TEST_ASSERT_EQUAL(-1, nextClip(0, 0));
    TEST_ASSERT_EQUAL(1, nextClip(0, 3));
    TEST_ASSERT_EQUAL(0, nextClip(2, 3));
    TEST_ASSERT_EQUAL(0, nextClip(-1, 3));
}

void test_clip_file_names() {
    TEST_ASSERT_TRUE(isClipFile("grandma.mjpeg"));
    TEST_ASSERT_TRUE(isClipFile("BEACH.MJPG"));
    TEST_ASSERT_FALSE(isClipFile("photo.jpg"));
    TEST_ASSERT_FALSE(isClipFile("._grandma.mjpeg"));
    TEST_ASSERT_FALSE(isClipFile(nullptr));
}

int main() {
    UNITY_BEGIN();
    RUN_TEST(test_decode_expander);
    RUN_TEST(test_screen_turns_off_after_idle_and_back_on);
    RUN_TEST(test_screen_timer_survives_millis_wrap);
    RUN_TEST(test_button_short_and_long_press);
    RUN_TEST(test_next_clip_loops);
    RUN_TEST(test_clip_file_names);
    return UNITY_END();
}
