// The Windows file dialog. `ui.desktop` has one too, but Blood 0.0.26 refuses to build that package on
// Windows (https://github.com/anomalyco/blood/issues/214).
#define COBJMACROS
#define UNICODE
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <shobjidl.h>
#include <stdint.h>

// Adds the path of `item` and a line break to `out`. Returns the new length, or -1 when it does not fit.
static int64_t add(IShellItem *item, char *out, int64_t len, int64_t size) {
    PWSTR path = NULL;
    if (FAILED(IShellItem_GetDisplayName(item, SIGDN_FILESYSPATH, &path))) return -1;
    int n = WideCharToMultiByte(CP_UTF8, 0, path, -1, NULL, 0, NULL, NULL);
    if (n <= 0 || len + n > size) {
        len = -1;
    } else {
        WideCharToMultiByte(CP_UTF8, 0, path, -1, out + len, n, NULL, NULL);
        out[len + n - 1] = '\n';
        len += n;
    }
    CoTaskMemFree(path);
    return len;
}

// Asks for files matching `types` ("*.png;*.jpg"), or for a folder. Writes the chosen paths to `out` as
// UTF-8 lines. Returns their length, 0 when the user cancels, and -1 on an error.
int64_t inkleech_pick(uint32_t folder, const char *types, size_t types_len, char *out, size_t size) {
    HRESULT com = CoInitializeEx(NULL, COINIT_APARTMENTTHREADED);
    int64_t len = -1;
    IFileOpenDialog *dialog = NULL;
    IShellItemArray *items = NULL;
    wchar_t filter[256];
    FILEOPENDIALOGOPTIONS options = 0;
    DWORD count = 0;

    if (FAILED(CoCreateInstance(&CLSID_FileOpenDialog, NULL, CLSCTX_INPROC_SERVER, &IID_IFileOpenDialog, (void **)&dialog))) goto end;
    if (FAILED(IFileOpenDialog_GetOptions(dialog, &options))) goto end;
    options |= FOS_FORCEFILESYSTEM | FOS_NOCHANGEDIR | (folder ? FOS_PICKFOLDERS : FOS_FILEMUSTEXIST | FOS_ALLOWMULTISELECT);
    if (FAILED(IFileOpenDialog_SetOptions(dialog, options))) goto end;
    if (!folder) {
        int n = MultiByteToWideChar(CP_UTF8, 0, types, (int)types_len, filter, 255);
        if (n <= 0) goto end;
        filter[n] = 0;
        COMDLG_FILTERSPEC spec = { filter, filter };
        if (FAILED(IFileOpenDialog_SetFileTypes(dialog, 1, &spec))) goto end;
    }
    HRESULT shown = IFileOpenDialog_Show(dialog, GetActiveWindow());
    if (shown == HRESULT_FROM_WIN32(ERROR_CANCELLED)) { len = 0; goto end; }
    if (FAILED(shown)) goto end;
    if (FAILED(IFileOpenDialog_GetResults(dialog, &items)) || FAILED(IShellItemArray_GetCount(items, &count))) goto end;
    len = 0;
    for (DWORD i = 0; i < count && len >= 0; i++) {
        IShellItem *item = NULL;
        if (FAILED(IShellItemArray_GetItemAt(items, i, &item))) { len = -1; break; }
        len = add(item, out, len, (int64_t)size);
        IShellItem_Release(item);
    }
end:
    if (items) IShellItemArray_Release(items);
    if (dialog) IFileOpenDialog_Release(dialog);
    if (SUCCEEDED(com)) CoUninitialize();
    return len;
}
