#include <windows.h>
BOOL WINAPI DllMain(HINSTANCE h, DWORD r, LPVOID v)
{
	if (r == DLL_PROCESS_ATTACH) {
		DisableThreadLibraryCalls(h);
		LoadLibraryW(L"rsaenh.dll");
	}
	return TRUE;
}
