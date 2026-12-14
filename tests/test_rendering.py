"""Optional native test of the actual drawing function; never creates a window."""
import os
from pathlib import Path
import shlex
import subprocess
import tempfile
import unittest


@unittest.skipUnless(os.environ.get('BATTERY_RENDER_TEST') == '1', 'Enable on a GTK build host with BATTERY_RENDER_TEST=1')
class RenderingTests(unittest.TestCase):
    def test_percentage_fits_and_unknown_capacity_renders(self):
        self.render('src/batt.c')

    def test_new_plugin_percentage_fits_and_unknown_capacity_renders(self):
        self.render('src/pplug-1.13/batt.c')

    def render(self, path):
        source = (Path(__file__).resolve().parents[1] / path).read_text()
        start = source.index('static void draw_icon (PtBattPlugin *pt, int lev, float r, float g, float b, int powered)\n{')
        end = source.index('/* Read the current charge state', start)
        function = source[start:end]
        harness = '''#include <gtk/gtk.h>
#include <stdio.h>
typedef struct { GtkWidget *plugin, *tray_icon; GdkPixbuf *flash, *plug; } PtBattPlugin;
#define wrap_icon_size(pt) 24
''' + function + '''
int main(int argc, char **argv) {
    gtk_init(&argc, &argv);
    PtBattPlugin p = {0};
    p.plugin = gtk_button_new();
    p.tray_icon = gtk_image_new();
    draw_icon(&p, 0, 0.2, 0.8, 0.2, 0);
    int small_width = gdk_pixbuf_get_width(gtk_image_get_pixbuf(GTK_IMAGE(p.tray_icon)));
    draw_icon(&p, 100, 0.2, 0.8, 0.2, 2);
    GdkPixbuf *full = gtk_image_get_pixbuf(GTK_IMAGE(p.tray_icon));
    g_assert_cmpint(gdk_pixbuf_get_width(full), >, small_width);
    const char *output = g_getenv("BATTERY_RENDER_OUTPUT");
    if (output) g_assert(gdk_pixbuf_save(full, output, "png", NULL, NULL));
    draw_icon(&p, -1, 0.2, 0.8, 0.2, 0);
    g_assert_nonnull(gtk_image_get_pixbuf(GTK_IMAGE(p.tray_icon)));
    draw_icon(&p, 500, 0.2, 0.8, 0.2, 0);
    g_assert_nonnull(gtk_image_get_pixbuf(GTK_IMAGE(p.tray_icon)));
    return 0;
}
'''
        flags = shlex.split(subprocess.check_output(['pkg-config', '--cflags', '--libs', 'gtk+-3.0'], text=True))
        with tempfile.TemporaryDirectory() as temporary:
            code = Path(temporary) / 'render.c'
            binary = Path(temporary) / 'render'
            code.write_text(harness)
            subprocess.run(['cc', str(code), '-o', str(binary), *flags], check=True, capture_output=True)
            subprocess.run([str(binary)], check=True, capture_output=True)
