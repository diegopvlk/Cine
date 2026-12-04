# save-session.py
#
# Copyright 2026 Diego Povliuk
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.
#
# SPDX-License-Identifier: GPL-3.0-or-later

import logging
import os
from gettext import gettext as _

from .preferences import settings
from .utils import LAST_PLAYLIST_FILE, idle_add_once, is_local_path

logger = logging.getLogger(__name__)


def save_last_playlist_file(win_mpv, clear_session=False):
    """Saves the current playlist to a m3u8 file."""

    try:
        with open(LAST_PLAYLIST_FILE, "w", encoding="utf-8") as f:
            if clear_session or win_mpv.idle_active:
                f.write("")
                return

            f.write("#EXTM3U\n")
            for item in win_mpv.playlist:
                path = item.get("filename")
                name_with_ext = os.path.basename(path)
                file_title = os.path.splitext(name_with_ext)[0]
                title = file_title

                if not is_local_path(path):
                    title = item.get("title") or file_title

                f.write(f"#EXTINF:{-1},{title}\n")
                f.write(f"{path}\n")
    except Exception:
        logger.exception("Failed to save last playlist file")


def restore_last_playlist(window):
    """Restore the last playlist if its the first window."""

    if not window.app.can_restore_session:
        return

    try:
        FILE = LAST_PLAYLIST_FILE

        if not os.path.exists(FILE) or os.path.getsize(FILE) == 0:
            window.realize()
            window.set_win_size_and_present()
            return

        window.realize()
        window.start_page.set_sensitive(False)
        idle_add_once(window.mpv.loadfile, FILE, "replace")
        idle_add_once(window.show_toast, _("Session Restored"), True)
    except Exception:
        logger.exception("Failed to restore last playlist file")
    finally:
        window.app.can_restore_session = False


def is_same_playlist(mpv_playlist):
    """Compares current playlist with the saved file from last session."""

    if not settings.get_boolean("save-session"):
        return

    try:
        with open(LAST_PLAYLIST_FILE, "r", encoding="utf-8") as f:
            saved_filenames = [
                line.strip() for line in f if line.strip() and not line.startswith("#")
            ]

        curr_filenames = [item.get("filename") for item in mpv_playlist]

        return saved_filenames == curr_filenames

    except Exception:
        logger.exception("Failed to read last playlist file")
        return False
