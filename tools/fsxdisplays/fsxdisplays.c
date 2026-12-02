/* fsxdisplays: print each display Wine sees, one per line, as FSX names its full-screen mode sections:
 *
 *     DISPLAY.Device.<adapter>.0.<output>\t<width>x<height>x32
 *
 * FSX goes full screen in the mode saved under that section (Mode=WxHx32). Any mode other than the display's
 * current one makes Wine switch the Mac's display mode each time FSX goes full screen and back, so ./fsxsilicon
 * sets each display's Mode to its desktop size. Displays are listed primary first (DXGI's order). */
#include <windows.h>
#include <stdio.h>

static void print_display(const DISPLAY_DEVICEA *dd, int output)
{
    DEVMODEA dm = { .dmSize = sizeof(dm) };

    if (EnumDisplaySettingsA(dd->DeviceName, ENUM_CURRENT_SETTINGS, &dm))
        printf("DISPLAY.Device.%s.0.%d\t%lux%lux32\n", dd->DeviceString, output, dm.dmPelsWidth, dm.dmPelsHeight);
}

int main(void)
{
    DISPLAY_DEVICEA dd = { .cb = sizeof(dd) };
    DWORD i;
    int output = 0;

    for (i = 0; EnumDisplayDevicesA(NULL, i, &dd, 0); i++)
        if ((dd.StateFlags & DISPLAY_DEVICE_ATTACHED_TO_DESKTOP) && (dd.StateFlags & DISPLAY_DEVICE_PRIMARY_DEVICE))
            print_display(&dd, output++);
    for (i = 0; EnumDisplayDevicesA(NULL, i, &dd, 0); i++)
        if ((dd.StateFlags & DISPLAY_DEVICE_ATTACHED_TO_DESKTOP) && !(dd.StateFlags & DISPLAY_DEVICE_PRIMARY_DEVICE))
            print_display(&dd, output++);
    return 0;
}
