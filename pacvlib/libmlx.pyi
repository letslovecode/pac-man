# flake8: noqa

import ctypes
from _ctypes import CFuncPtr as _CFuncPtr
from collections.abc import Callable
from typing import overload, type_check_only

lib: str
lib_name: str
system: str

c_int32 = ctypes.c_int32
c_uint32 = ctypes.c_uint32
c_uint8 = ctypes.c_uint8
c_size_t = ctypes.c_size_t
c_bool = ctypes.c_bool
c_double = ctypes.c_double
c_char_p = ctypes.c_char_p
c_void_p = ctypes.c_void_p

MLX_KEY_SPACE: int
MLX_KEY_APOSTROPHE: int
MLX_KEY_COMMA: int
MLX_KEY_MINUS: int
MLX_KEY_PERIOD: int
MLX_KEY_SLASH: int
MLX_KEY_0: int
MLX_KEY_1: int
MLX_KEY_2: int
MLX_KEY_3: int
MLX_KEY_4: int
MLX_KEY_5: int
MLX_KEY_6: int
MLX_KEY_7: int
MLX_KEY_8: int
MLX_KEY_9: int
MLX_KEY_SEMICOLON: int
MLX_KEY_EQUAL: int
MLX_KEY_A: int
MLX_KEY_B: int
MLX_KEY_C: int
MLX_KEY_D: int
MLX_KEY_E: int
MLX_KEY_F: int
MLX_KEY_G: int
MLX_KEY_H: int
MLX_KEY_I: int
MLX_KEY_J: int
MLX_KEY_K: int
MLX_KEY_L: int
MLX_KEY_M: int
MLX_KEY_N: int
MLX_KEY_O: int
MLX_KEY_P: int
MLX_KEY_Q: int
MLX_KEY_R: int
MLX_KEY_S: int
MLX_KEY_T: int
MLX_KEY_U: int
MLX_KEY_V: int
MLX_KEY_W: int
MLX_KEY_X: int
MLX_KEY_Y: int
MLX_KEY_Z: int
MLX_KEY_LEFT_BRACKET: int
MLX_KEY_BACKSLASH: int
MLX_KEY_RIGHT_BRACKET: int
MLX_KEY_GRAVE_ACCENT: int
MLX_KEY_ESCAPE: int
MLX_KEY_ENTER: int
MLX_KEY_TAB: int
MLX_KEY_BACKSPACE: int
MLX_KEY_INSERT: int
MLX_KEY_DELETE: int
MLX_KEY_RIGHT: int
MLX_KEY_LEFT: int
MLX_KEY_DOWN: int
MLX_KEY_UP: int
MLX_KEY_PAGE_UP: int
MLX_KEY_PAGE_DOWN: int
MLX_KEY_HOME: int
MLX_KEY_END: int
MLX_KEY_CAPS_LOCK: int
MLX_KEY_SCROLL_LOCK: int
MLX_KEY_NUM_LOCK: int
MLX_KEY_PRINT_SCREEN: int
MLX_KEY_PAUSE: int
MLX_KEY_F1: int
MLX_KEY_F2: int
MLX_KEY_F3: int
MLX_KEY_F4: int
MLX_KEY_F5: int
MLX_KEY_F6: int
MLX_KEY_F7: int
MLX_KEY_F8: int
MLX_KEY_F9: int
MLX_KEY_F10: int
MLX_KEY_F11: int
MLX_KEY_F12: int
MLX_KEY_F13: int
MLX_KEY_F14: int
MLX_KEY_F15: int
MLX_KEY_F16: int
MLX_KEY_F17: int
MLX_KEY_F18: int
MLX_KEY_F19: int
MLX_KEY_F20: int
MLX_KEY_F21: int
MLX_KEY_F22: int
MLX_KEY_F23: int
MLX_KEY_F24: int
MLX_KEY_F25: int
MLX_KEY_KP_0: int
MLX_KEY_KP_1: int
MLX_KEY_KP_2: int
MLX_KEY_KP_3: int
MLX_KEY_KP_4: int
MLX_KEY_KP_5: int
MLX_KEY_KP_6: int
MLX_KEY_KP_7: int
MLX_KEY_KP_8: int
MLX_KEY_KP_9: int
MLX_KEY_KP_DECIMAL: int
MLX_KEY_KP_DIVIDE: int
MLX_KEY_KP_MULTIPLY: int
MLX_KEY_KP_SUBTRACT: int
MLX_KEY_KP_ADD: int
MLX_KEY_KP_ENTER: int
MLX_KEY_KP_EQUAL: int
MLX_KEY_LEFT_SHIFT: int
MLX_KEY_LEFT_CONTROL: int
MLX_KEY_LEFT_ALT: int
MLX_KEY_LEFT_SUPER: int
MLX_KEY_RIGHT_SHIFT: int
MLX_KEY_RIGHT_CONTROL: int
MLX_KEY_RIGHT_ALT: int
MLX_KEY_RIGHT_SUPER: int
MLX_KEY_MENU: int
MLX_CURSOR_ARROW: int
MLX_CURSOR_IBEAM: int
MLX_CURSOR_CROSSHAIR: int
MLX_CURSOR_HAND: int
MLX_CURSOR_HRESIZE: int
MLX_CURSOR_VRESIZE: int
MLX_MOUSE_NORMAL: int
MLX_MOUSE_HIDDEN: int
MLX_MOUSE_DISABLED: int
MLX_MOUSE_BUTTON_LEFT: int
MLX_MOUSE_BUTTON_RIGHT: int
MLX_MOUSE_BUTTON_MIDDLE: int
MLX_SHIFT: int
MLX_CONTROL: int
MLX_ALT: int
MLX_SUPERKEY: int
MLX_CAPSLOCK: int
MLX_NUMLOCK: int
MLX_RELEASE: int
MLX_PRESS: int
MLX_REPEAT: int
MLX_STRETCH_IMAGE: int
MLX_FULLSCREEN: int
MLX_MAXIMIZED: int
MLX_DECORATED: int
MLX_HEADLESS: int
MLX_SETTINGS_MAX: int

class mlx_instance_t(ctypes.Structure):
    """A placed image instance with position, depth, and visibility."""
    x: int
    y: int
    z: int
    enabled: bool

@type_check_only
class _MlxInstancePointer(ctypes._Pointer[mlx_instance_t]):
    # ctypes pointer indexing defaults to Any; these elements are structures.
    @overload
    def __getitem__(self, key: int, /) -> mlx_instance_t: ...
    @overload
    def __getitem__(self, key: slice, /) -> list[mlx_instance_t]: ...

class mlx_image_t(ctypes.Structure):
    """Native image data and its instances in the window."""
    width: int
    height: int
    pixels: ctypes._Pointer[ctypes.c_uint8]
    instances: _MlxInstancePointer
    count: int
    enabled: bool
    context: int | None

class mlx_t(ctypes.Structure):
    """Native window context, dimensions, and frame timing."""
    window: int | None
    context: int | None
    width: int
    height: int
    delta_time: float

class mlx_texture_t(ctypes.Structure):
    """Native texture dimensions, pixel format, and pixel buffer."""
    width: int
    height: int
    bytes_per_pixel: int
    pixels: ctypes._Pointer[ctypes.c_uint8]

class xpm_t(ctypes.Structure):
    """Native XPM texture and its color-encoding metadata."""
    texture: mlx_texture_t
    color_count: int
    cpp: int
    mode: bytes

class mlx_key_data_t(ctypes.Structure):
    """A keyboard event with key, action, and modifier data."""
    key: int
    action: int
    os_key: int
    modifier: int

# CFUNCTYPE creates callback classes at runtime. Their Python callbacks receive
# plain Python values; c_void_p arguments become an integer address or None.
class mlx_scrollfunc(_CFuncPtr):
    def __init__(self, func: Callable[[float, float, int | None], None], /) -> None: ...
    def __call__(self, x: float, y: float, param: ctypes._CVoidPLike | None, /) -> None: ...

class mlx_mousefunc(_CFuncPtr):
    def __init__(self, func: Callable[[int, int, int, int | None], None], /) -> None: ...
    def __call__(self, button: int, action: int, mods: int, param: ctypes._CVoidPLike | None, /) -> None: ...

class mlx_cursorfunc(_CFuncPtr):
    def __init__(self, func: Callable[[float, float, int | None], None], /) -> None: ...
    def __call__(self, x: float, y: float, param: ctypes._CVoidPLike | None, /) -> None: ...

class mlx_keyfunc(_CFuncPtr):
    def __init__(self, func: Callable[[mlx_key_data_t, int | None], None], /) -> None: ...
    def __call__(self, keydata: mlx_key_data_t, param: ctypes._CVoidPLike | None, /) -> None: ...

class mlx_resizefunc(_CFuncPtr):
    def __init__(self, func: Callable[[int, int, int | None], None], /) -> None: ...
    def __call__(self, width: int, height: int, param: ctypes._CVoidPLike | None, /) -> None: ...

class mlx_closefunc(_CFuncPtr):
    def __init__(self, func: Callable[[int | None], None], /) -> None: ...
    def __call__(self, param: ctypes._CVoidPLike | None, /) -> None: ...

class mlx_loop_hook_func(_CFuncPtr):
    def __init__(self, func: Callable[[int | None], None], /) -> None: ...
    def __call__(self, param: ctypes._CVoidPLike | None, /) -> None: ...

@type_check_only
class _MlxLib:
    """Functions with explicit argtypes/restype configured in libmlx.py."""
    def mlx_strerror(self, errno: int, /) -> bytes | None:
        """Return the error message (c_char_p becomes bytes or None)."""
        ...
    def mlx_get_errno(self) -> int:
        """Return the last library error code."""
        ...
    def mlx_init(
        self, width: int, height: int, title: bytes, resize: bool, /
    ) -> ctypes._Pointer[mlx_t]:
        """Create a window; return its context or null on failure."""
        ...
    def mlx_new_image(
        self, mlx: ctypes._Pointer[mlx_t], width: int, height: int, /
    ) -> ctypes._Pointer[mlx_image_t]:
        """Return an image pointer; check bool(result) before using .contents."""
        ...
    def mlx_image_to_window(
        self, mlx: ctypes._Pointer[mlx_t], img: ctypes._Pointer[mlx_image_t], x: int, y: int, /
    ) -> int:
        """Place an image and return its instance index, or -1 on failure."""
        ...
    def mlx_put_pixel(
        self, img: ctypes._Pointer[mlx_image_t], x: int, y: int, color: int, /
    ) -> None:
        """Write one packed RGBA color at the given image coordinates."""
        ...
    def mlx_delete_image(
        self, mlx: ctypes._Pointer[mlx_t], img: ctypes._Pointer[mlx_image_t], /
    ) -> None:
        """Free an image and remove its window instances."""
        ...
    def mlx_loop(
        self, mlx: ctypes._Pointer[mlx_t], /
    ) -> None:
        """Process window events and rendering until closure is requested."""
        ...
    def mlx_loop_hook(
        self, mlx: ctypes._Pointer[mlx_t], fn: mlx_loop_hook_func, param: ctypes._CVoidPLike | None, /
    ) -> bool:
        """Register a loop callback and report whether registration succeeded."""
        ...
    def mlx_close_window(
        self, mlx: ctypes._Pointer[mlx_t], /
    ) -> None:
        """Request that the window close and the event loop stop."""
        ...
    def mlx_terminate(
        self, mlx: ctypes._Pointer[mlx_t], /
    ) -> None:
        """Release the MLX context and its window resources."""
        ...
    def mlx_is_key_down(
        self, mlx: ctypes._Pointer[mlx_t], key: int, /
    ) -> bool:
        """Report whether the given key is currently held down."""
        ...
    def mlx_load_png(
        self, path: bytes, /
    ) -> ctypes._Pointer[mlx_texture_t]:
        """Load a PNG texture, or return a null pointer on failure."""
        ...
    def mlx_texture_to_image(
        self, mlx: ctypes._Pointer[mlx_t], texture: ctypes._Pointer[mlx_texture_t], /
    ) -> ctypes._Pointer[mlx_image_t]:
        """Create an image from a loaded texture."""
        ...
    def mlx_delete_texture(
        self, texture: ctypes._Pointer[mlx_texture_t], /
    ) -> None:
        """Free a loaded texture and its pixel buffer."""
        ...
    def mlx_set_setting(
        self, setting: int, value: int, /
    ) -> None:
        """Set a library option before creating a window."""
        ...
    def mlx_get_time(self) -> float:
        """Return elapsed library time in seconds."""
        ...
    def mlx_key_hook(
        self,
        mlx: ctypes._Pointer[mlx_t],
        fn: mlx_keyfunc,
        param: ctypes._CVoidPLike | None,
        /,
    ) -> None: ...
mlx: _MlxLib
