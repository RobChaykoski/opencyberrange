# System Requirements

You access the platform through a web browser. **RangeBox** is the default way
to reach lab targets: it runs a Kali, Ubuntu, or REMnux desktop in your browser
and needs no VPN. A WireGuard VPN client is optional for advanced learners when
an instructor explicitly approves direct access from their own machine.

## What you need

| Requirement | Detail |
| --- | --- |
| Web browser | A current version of Chrome, Firefox, Edge, or Safari. JavaScript must be enabled. |
| Network to the platform | Outbound HTTPS on TCP 443 to the platform address. |
| Account | A registered account that an administrator has approved. See [Registering an Account](04_Registering_an_Account.md). |
| Keyboard and mouse | Recommended for RangeBox and lab work. A phone can use the dashboard and reading views; RangeBox shows a desktop-recommended notice on small touch screens. |
| VPN client (optional) | Only when your instructor approves direct access from your own machine. See [Installing WireGuard on Linux](../05_VPN_Setup_Guide/03_Installing_WireGuard_on_Linux.md), [Windows](../05_VPN_Setup_Guide/04_Installing_WireGuard_on_Windows.md), or [macOS](../05_VPN_Setup_Guide/05_Installing_WireGuard_on_macOS.md). |
| VPN network path (optional) | Outbound UDP on port 51820 to the platform, so the WireGuard tunnel can connect. |

## When you can skip the VPN

You can skip the VPN for any RangeBox-enabled lab. When you launch the lab,
choose RangeBox and the desktop opens on the isolated lab network through the
browser. The lab page tells you whether a lab supports RangeBox. See
[Working Inside a Lab](../02_Student_Guide/06_Working_Inside_a_Lab.md) and
[VPN Overview](../05_VPN_Setup_Guide/01_VPN_Overview.md).

## A note on smaller screens

On a phone-width screen the sidebar becomes an off-canvas navigation drawer
opened from the top-bar menu button, and a bottom tab bar carries the main
student destinations. A laptop or desktop screen gives you the most room for
lab desktops, consoles, and wide tables.

!!! tip
    Collapse the sidebar with the chevron while you work inside a lab so the
    workspace has more room.

If you have trouble connecting after setup, see
[Troubleshooting VPN Issues](../05_VPN_Setup_Guide/08_Troubleshooting_VPN_Issues.md)
or [Lab Fails to Start](../07_Troubleshooting/03_Lab_Fails_to_Start.md).
