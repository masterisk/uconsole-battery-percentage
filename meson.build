project('uconsole-battery-percentage', 'c', 'cpp', version: '0.2.0',
  default_options: ['c_std=c11', 'cpp_std=c++17', 'buildtype=release'])
add_project_arguments('-D_GNU_SOURCE', '-DPLUGIN_NAME="batt"',
  '-DPACKAGE_LOCALE_DIR="/usr/share/locale"',
  '-DPACKAGE_DATA_DIR="/usr/share/wf-panel-pi"',
  '-DGETTEXT_PACKAGE="wfplug_batt"', language: ['c', 'cpp'])
source_dir = get_option('plugin_api') == 'modern' ? 'src/pplug-1.13/' : 'src/'
shared_module('batt', [source_dir + 'batt.c', source_dir + 'batt_sys.c', source_dir + 'batt.cpp'],
  dependencies: [dependency('gtkmm-3.0'), dependency('wf-panel-pi'), dependency('gtk-layer-shell-0')])
