import os
import re
import subprocess

import qtile_extras.hook
from libqtile import bar, hook, layout, qtile
from libqtile.config import Group, Key, Match, Screen
from libqtile.lazy import lazy
from libqtile.log_utils import logger
from libqtile.utils import send_notification
from qtile_extras import widget
from qtile_extras.widget import Net
from qtile_extras.widget.decorations import RectDecoration
from qtile_extras.widget.mixins import ConnectionCheckMixin

# from themes.tokyonight import colors
from themes.monochrome import colors

mod = "mod4"
terminal = "kitty"
browser = "firefox"


class NetWidget(Net, ConnectionCheckMixin):
    def __init__(self, **config):
        Net.__init__(self, **config)
        self.add_defaults(ConnectionCheckMixin.defaults)
        ConnectionCheckMixin.__init__(self)

    def _configure(self, qtile, bar):
        Net._configure(self, qtile, bar)
        ConnectionCheckMixin._configure(self)

    def poll(self):
        if not self.is_connected:
            return "Offline"

        return super().poll()


def get_target():
    path = "/tmp/targets.txt"
    if not os.path.exists(path):
        return "No target"
    with open(path, "r") as f:
        contenido = f.readlines()[-1]
        return contenido.strip() if contenido else "Empty file"


keys = [
    Key(key[0], key[1], *key[2:])
    for key in [
        # ------------ Window Configs ------------
        # Switch between windows in current stack pane
        ([mod], "j", lazy.layout.down()),
        ([mod], "k", lazy.layout.up()),
        ([mod], "h", lazy.layout.left()),
        ([mod], "l", lazy.layout.right()),
        # Change window sizes (MonadTall)
        ([mod, "shift"], "l", lazy.layout.grow()),
        ([mod, "shift"], "h", lazy.layout.shrink()),
        # Toggle floating
        ([mod, "shift"], "f", lazy.window.toggle_floating()),
        # Move windows up or down in current stack
        ([mod, "shift"], "j", lazy.layout.shuffle_down()),
        ([mod, "shift"], "k", lazy.layout.shuffle_up()),
        # Toggle between different layouts as defined below
        ([mod], "Tab", lazy.next_layout()),
        ([mod, "shift"], "Tab", lazy.prev_layout()),
        # Kill window
        ([mod], "w", lazy.window.kill()),
        # Switch focus of monitors
        ([mod], "period", lazy.screen.next_group()),
        ([mod], "comma", lazy.screen.prev_group()),
        # Restart Qtile
        ([mod, "control"], "r", lazy.restart()),
        ([mod, "control"], "q", lazy.shutdown()),
        # ------------ App Configs ------------
        # Lock Screen
        ([mod], "x", lazy.spawn("betterlockscreen -l")),
        # Menu
        ([mod], "space", lazy.spawn("rofi -show drun")),
        # Window Nav
        ([mod, "shift"], "m", lazy.spawn("rofi -show")),
        # Browser
        ([mod], "b", lazy.spawn("zen")),
        # File Explorer
        ([mod], "e", lazy.spawn("thunar")),
        # Terminal
        ([mod], "Return", lazy.spawn("kitty")),
        # Redshift
        ([mod], "r", lazy.spawn("redshift -O 2400")),
        ([mod, "shift"], "r", lazy.spawn("redshift -x")),
        # Screenshot
        (
            [mod],
            "s",
            lazy.spawn("flameshot full --clipboard -p  /home/esz/Imágenes/Capturas"),
        ),
        (
            [mod, "shift"],
            "s",
            lazy.spawn("flameshot gui -p /home/esz/Imágenes/Capturas --clipboard "),
        ),
        (
            [mod, "control"],
            "s",
            lazy.spawn("flameshot gui --clipboard"),
        ),
        # ------------ Hardware Configs ------------
        # Volume
        (
            [mod],
            "m",
            lazy.spawn("pactl set-sink-mute @DEFAULT_SINK@ toggle"),
        ),
        (
            [mod],
            "XF86AudioLowerVolume",
            lazy.spawn("pactl set-sink-volume @DEFAULT_SINK@ -5%"),
        ),
        (
            [],
            "XF86AudioRaiseVolume",
            lazy.spawn("pactl set-sink-volume @DEFAULT_SINK@ +5%"),
        ),
        ([], "XF86AudioMute", lazy.spawn("pactl set-sink-mute @DEFAULT_SINK@ toggle")),
        # Brightness
        ([], "XF86MonBrightnessUp", lazy.spawn("brightnessctl set +5%")),
        ([], "XF86MonBrightnessDown", lazy.spawn("brightnessctl set 5%-")),
    ]
]

groups = [
    Group("1", label="あ", layout="max"),
    Group(
        "2",
        label="き",
        layout="max",
        matches=[Match(wm_class=re.compile(r"^(librewolf|zen)$"))],
    ),
    Group("3", label="い", layout="max"),
    Group("4", label="う", layout="max"),
    Group("5", label="え", layout="max"),
    # Group('6', label="七", layout="max"),
    # Group('7', label="八", layout="max"),
    # Group('8', label="九", layout="max"),
]


for i in groups:
    keys.extend(
        [
            Key(
                [mod],
                i.name,
                lazy.group[i.name].toscreen(),
                desc="Switch to group {}".format(i.name),
            ),
            # mod1 + shift + letter of group = switch to & move focused window to group
            Key(
                [mod, "shift"],
                i.name,
                lazy.window.togroup(i.name, switch_group=True),
                desc="Switch to & move focused window to group {}".format(i.name),
            ),
        ]
    )


colors = colors["hack"]

layout_theme = {
    "border_width": 2,
    "margin": 5,
    "border_focus": colors["white"],
    "border_normal": colors["gray5"],
}

layouts = [
    # layout.Columns(border_focus_stack=["#d75f5f", "#8f3d3d"], border_width=4),
    # Try more layouts by unleashing below layouts.
    # layout.Stack(num_stacks=2),
    # layout.Bsp(),
    # layout.Matrix(),
    layout.Max(**layout_theme),
    layout.MonadTall(**layout_theme),
    layout.MonadWide(**layout_theme),
    # layout.RatioTile(),
    # layout.Tile(),
    # layout.TreeTab(),
    # layout.VerticalTile(),
    # layout.Zoomy(),
]

widget_defaults = dict(
    font="Hack Nerd Font",
    padding=5,
    fontsize=15,
    foreground=colors["white"],
    background=colors["black"],
)
extension_defaults = widget_defaults.copy()

decor_default = {
    "decorations": [
        RectDecoration(
            colour=colors["gray2"],
            radius=5,
            filled=True,
            padding_y=5,
            padding_x=10,
            group=False,
        )
    ],
    "padding": 17,
}

decor_powermenu = {
    "decorations": [
        RectDecoration(
            colour=colors["gray9"],
            radius=5,
            filled=True,
            padding_y=5,
            padding_x=10,
            group=False,
        )
    ],
    "padding": 17,
}

decor_left_widget = {
    "decorations": [
        RectDecoration(
            colour=colors["gray2"],
            radius=[0, 4, 4, 0],
            filled=True,
            padding_y=5,
            clip=True,
        )
    ],
    "padding": 8,
}
decor_left_img = {
    "decorations": [
        RectDecoration(
            colour=colors["gray9"],
            radius=[4, 0, 0, 4],
            filled=True,
            padding_y=5,
            clip=True,
        )
    ],
    "padding": 5,
}
decor_left_img_clock = {
    "decorations": [
        RectDecoration(
            colour=colors["gray9"],
            radius=[4, 0, 0, 4],
            filled=True,
            padding_y=5,
            clip=True,
        )
    ],
    "padding": -1,
}
decor_right_widget = {
    "decorations": [
        RectDecoration(
            colour=colors["gray2"],
            radius=[4, 0, 0, 4],
            filled=True,
            padding_y=5,
            clip=True,
        )
    ],
    "padding": 8,
}
decor_right_img = {
    "decorations": [
        RectDecoration(
            colour=colors["gray9"],
            radius=[0, 4, 4, 0],
            filled=True,
            padding_y=5,
            clip=True,
        )
    ],
    "padding": 5,
}


def init_widgets():
    return [
        widget.Spacer(length=10),
        widget.CurrentLayoutIcon(
            **decor_left_img,
            custom_icon_paths=[os.path.expanduser("~/.config/qtile/icons/")],
            scale=0.57,
            foreground=colors["black"],
            use_mask=True,
        ),
        widget.CurrentLayout(
            **decor_left_widget,
        ),
        widget.Spacer(length=10),
        widget.Image(
            filename="~/.config/qtile/assets/eye.svg",
            **decor_left_img,
            margin_y=8,
        ),
        widget.GenPollText(func=get_target, update_interval=2, **decor_left_widget),
        widget.Spacer(length=10),
        widget.Image(
            filename="~/.config/qtile/assets/clock.svg",
            **decor_left_img,
            margin_y=8,
        ),
        widget.Clock(
            format="%H:%M",
            foreground=colors["white"],
            mouse_callbacks={
                "Button1": lazy.spawn("gsimplecal"),
                "Button3": lazy.spawn("killall -q gsimplecal"),
            },
            **decor_left_widget,
        ),
        widget.Spacer(length=bar.STRETCH),
        widget.GroupBox(
            padding=5,
            highlight_method="block",
            active=colors["gray6"],
            inactive=colors["white"],
            rounded=True,
            disable_drag=True,
            highlight_color=colors["red"],
            this_current_screen_border=colors["gray2"],
            this_screen_border=colors["gray1"],
            other_current_screen_border=colors["black"],
            other_screen_border=colors["black"],
            urgent_border=colors["red"],
            urgent_text=colors["red"],
            hide_unused=True,
        ),
        widget.Spacer(length=bar.STRETCH),
        widget.Systray(),
        widget.Spacer(length=10),
        widget.StatusNotifier(
            **decor_default,
        ),
        widget.CheckUpdates(
            distro="Arch_checkupdates",
            update_interval=5,
            display_format="{updates} Pkgs",
            foreground=colors["white"],
            background=colors["black"],
            colour_have_updates=colors["white"],
            colour_no_updates=colors["white"],
            no_update_string="No updates",
            **decor_right_widget,
        ),
        widget.Image(
            filename="~/.config/qtile/assets/download.svg",
            **decor_right_img,
            margin_y=8,
        ),
        widget.Spacer(length=10),
        widget.PulseVolumeExtra(
            text_format="",
            unmute_format="",
            mute_format="",
            mode="bar",
            padding=0,
            bar_width=0,
        ),
        widget.PulseVolume(
            unmute_format="{volume}%",
            mute_format="muted",
            mouse_callbacks={
                "Button3": lazy.spawn("pavucontrol"),
                "Button2": lazy.spawn("pkill -f 'pavucontrol'"),
            },
            **decor_right_widget,
        ),
        widget.Image(
            name="volume_icon",
            **decor_right_img,
            margin_y=8,
        ),
        widget.Spacer(length=10),
        widget.CPU(**decor_right_widget, format="{load_percent}%"),
        widget.Image(
            filename="~/.config/qtile/assets/cpu.svg",
            **decor_right_img,
            margin_y=8,
        ),
        widget.Spacer(length=10),
        NetWidget(
            update_interval=1,
            check_connection_interval=1,
            format="{total:.0f} {total_suffix}",
            interface="enp5s0",
            mouse_callbacks={
                "Button1": lazy.spawn("kitty -e nmtui"),
                "Button3": lazy.spawn("pkill -f 'kitty -e nmtui'"),
            },
            **decor_right_widget,
        ),
        widget.Image(
            name="connection_icon",
            **decor_right_img,
            margin_y=8,
        ),
        widget.Spacer(length=10),
        widget.Memory(
            format="{MemUsed:.2f}{mm}",
            measure_mem="G",
            mouse_callbacks={
                "Button1": lazy.spawn(
                    "kitty --class floating -o remember_window_size=no -o initial_window_width=1000 -o initial_window_height=600 -e btop"
                ),
                "Button3": lazy.spawn(
                    "pkill -f 'kitty --class floating -o remember_window_size=no -o initial_window_width=1000 -o initial_window_height=600 -e btop'"
                ),
            },
            update_interval=1,
            **decor_right_widget,
        ),
        widget.Image(
            filename="~/.config/qtile/assets/ram.svg",
            **decor_right_img,
            margin_y=8,
        ),
        widget.Image(
            filename="~/.config/qtile/assets/power.svg",
            **decor_powermenu,
            margin_y=9,
            mouse_callbacks={
                "Button1": lazy.spawn("/home/esz/.config/rofi/powermenu.sh"),
                "Button3": lazy.spawn("rofi -show drun"),
            },
        ),
        # widget.UPowerWidget(
        #    battery_name="BAT0",
        #    border_charge_colour="#00FF00",
        #    border_colour=colors["gray6"],
        #    border_critical_colour="#FF0000",
        #    percentage_low=0.15,
        #    percentage_critical=0.05,
        #    margin=3,
        #    update_interval=10,
        #    battery_width=25,
        #    battery_height=13,
        #    background="#000000",
        #    text_discharging="({percentage:.0f}%) {tte} until empty",
        #    text_displaytime=5,
        # ),
    ]


def status_bar(widgets):
    return bar.Bar(widgets, 34, margin=[5, 5, 1, 5])


screens = [Screen(top=status_bar(init_widgets()))]

xrandr = "xrandr | grep -w 'connected'"

command = subprocess.run(
    xrandr,
    shell=True,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
)

if command.returncode != 0:
    error = command.stderr.decode("UTF-8")
    logger.error(f"Failed counting monitors using {xrandr}:\n{error}")
    connected_monitors = 1
else:
    # Check the output of the xrandr command, if a monitor is connected
    # but turned off, then it will not show any resolution for that montior.
    xrandr_output = command.stdout.decode("UTF-8").split("\n")[:-1]
    resolutions = map(lambda output: output.split(" ")[2], xrandr_output)
    connected_monitors = len([r for r in resolutions if not r.startswith("(")])

# if connected_monitors == 3:
#     screens = [Screen(top=status_bar(secondary_widgets()))]
#     screens.append(Screen(top=status_bar(secondary_widgets())))
#     screens.append(Screen(top=bar.Bar(primary_widgets(), 39, opacity=1))) # 4K Monitor
# elif connected_monitors == 2:
#     screens = [Screen(top=status_bar(secondary_widgets()))]
#     screens.append(Screen(top=bar.Bar(primary_widgets(), 39, opacity=1))) # 4K Monitor

for _ in range(1, connected_monitors):
    screens.append(Screen(top=status_bar(init_widgets())))


dgroups_key_binder = None
dgroups_app_rules = []  # type: list
follow_mouse_focus = True
bring_front_click = True
cursor_warp = False
floating_layout = layout.Floating(
    float_rules=[
        # Run the utility of `xprop` to see the wm class and name of an X client.
        *layout.Floating.default_float_rules,
        Match(wm_class="confirmreset"),  # gitk
        Match(wm_class="makebranch"),  # gitk
        Match(wm_class="maketag"),  # gitk
        Match(wm_class="ssh-askpass"),  # ssh-askpass
        Match(title="branchdialog"),  # gitk
        Match(title="pinentry"),  # GPG key password entry
        Match(wm_class="floating"),
    ],
    border_focus=colors["white"],
    border_width=2,
)
auto_fullscreen = True
focus_on_window_activation = "smart"
reconfigure_screens = False

# If things like steam games want to auto-minimize themselves when losing
# focus, should we respect this or not?
auto_minimize = True

# When using the Wayland backend, this can be used to configure input devices.
wl_input_rules = None

# XXX: Gasp! We're lying here. In fact, nobody really uses or cares about this
# string besides java UI toolkits; you can see several discussions on the
# mailing lists, GitHub issues, and other WM documentation that suggest setting
# this string if your java app doesn't work correctly. We may as well just lie
# and say that we're a working one by default.
#
# We choose LG3D to maximize irony: it is a 3D non-reparenting WM written in
# java that happens to be on java's whitelist.
wmname = "LG3D"


@qtile_extras.hook.subscribe.volume_change
@qtile_extras.hook.subscribe.volume_mute_change
def vol_change(volume, muted):

    user = os.getlogin()
    base_path = f"/home/{user}/.config/qtile/assets"
    icon_path = None

    if not muted:
        if volume < 15:
            icon_path = f"{base_path}/volume1.svg"
        elif volume < 25:
            icon_path = f"{base_path}/volume2.svg"
        elif volume <= 153:
            icon_path = f"{base_path}/volume3.svg"
    else:
        icon_path = f"{base_path}/muted.svg"

    if icon_path:
        widget = qtile.widgets_map.get("volume_icon")
        if widget and hasattr(widget, "update"):
            widget.update(icon_path)


@hook.subscribe.startup_once
def autostart():
    home = os.path.expanduser("~/.config/qtile/autostart.sh")
    subprocess.run([home])


@hook.subscribe.startup
def run_every_startup():

    nmcli = "nmcli device status | awk '{print$2}'  | sed -n '2p'"
    command = subprocess.run(
        nmcli,
        shell=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )

    if command.returncode != 0:
        error = command.stderr.decode("UTF-8")
        logger.error(f"{error}")

    stdout = command.stdout.decode("UTF-8").strip().capitalize()

    if stdout == "Wifi":
        widget = qtile.widgets_map.get("connection_icon")
        if widget and hasattr(widget, "update"):
            icon_path = "/home/esz/.config/qtile/assets/wifi.svg"
            widget.update(icon_path)
    else:
        widget = qtile.widgets_map.get("connection_icon")
        if widget and hasattr(widget, "update"):
            icon_path = "/home/esz/.config/qtile/assets/ethernet.svg"
            widget.update(icon_path)

    send_notification("Connection type", f"{stdout}")
