// SPDX-License-Identifier: AGPL-3.0-only
// Unofficial Unsloth Creative overlay. Upstream Studio is by the Unsloth team.
import { useNavigate, useRouterState } from "@tanstack/react-router";
import { Image, Film, AudioLines, Library, Boxes, Activity, Code, Settings, LogOut, ExternalLink } from "lucide-react";
import {
  Sidebar, SidebarHeader, SidebarContent, SidebarFooter,
  SidebarMenu, SidebarMenuItem, SidebarMenuButton, SidebarSeparator, useSidebar,
} from "@/components/ui/sidebar";
import { useSettingsDialogStore } from "@/features/settings/stores/settings-dialog-store";
import { AUTH_SESSION_ENDING_EVENT, clearAuthTokens, logout } from "@/features/auth";
import { TooltipProvider } from "@/components/ui/tooltip";

const pages = [
  { to: "/images", label: "Images", Icon: Image },
  { to: "/video", label: "Video", Icon: Film },
  { to: "/audio", label: "Audio", Icon: AudioLines },
  { to: "/library", label: "Library", Icon: Library },
  { to: "/hub", label: "Models", Icon: Boxes },
  { to: "/monitor", label: "Monitor", Icon: Activity },
  { to: "/api-monitor", label: "API", Icon: Code },
] as const;

export function CreativeSidebar() {
  const navigate = useNavigate();
  const pathname = useRouterState({ select: (state) => state.location.pathname });
  const { isMobile, setOpenMobile } = useSidebar();
  const closeMobile = () => { if (isMobile) setOpenMobile(false); };
  async function signOut() {
    if (!window.dispatchEvent(new Event(AUTH_SESSION_ENDING_EVENT, { cancelable: true }))) return;
    try { await logout(); } catch { clearAuthTokens(); }
    closeMobile();
    void navigate({ to: "/login" });
  }
  return (
    <TooltipProvider>
      <Sidebar collapsible="icon" variant="sidebar" className="font-heading">
        <SidebarHeader>
          <SidebarMenu>
            <SidebarMenuItem>
              <SidebarMenuButton onClick={() => { closeMobile(); void navigate({ to: "/images" }); }} tooltip="Unsloth Creative">
                <img src="/circle-logo-small.png" alt="Unsloth" className="size-5 rounded-full" />
                <span className="font-semibold">Unsloth Creative</span>
              </SidebarMenuButton>
            </SidebarMenuItem>
          </SidebarMenu>
        </SidebarHeader>
        <SidebarContent>
          <SidebarMenu>
            {pages.map(({ to, label, Icon }) => (
              <SidebarMenuItem key={to}>
                <SidebarMenuButton isActive={pathname === to} tooltip={label}
                  onClick={() => { closeMobile(); void navigate({ to }); }}>
                  <Icon className="size-4" aria-hidden="true" />
                  <span>{label}</span>
                </SidebarMenuButton>
              </SidebarMenuItem>
            ))}
          </SidebarMenu>
        </SidebarContent>
        <SidebarFooter>
          <SidebarSeparator />
          <SidebarMenu>
            <SidebarMenuItem>
              <SidebarMenuButton tooltip="Settings" onClick={() => {
                closeMobile(); useSettingsDialogStore.getState().openDialog();
              }}>
                <Settings className="size-4" aria-hidden="true" /><span>Settings</span>
              </SidebarMenuButton>
            </SidebarMenuItem>
            <SidebarMenuItem>
              <SidebarMenuButton tooltip="Sign out" onClick={() => void signOut()}>
                <LogOut className="size-4" aria-hidden="true" /><span>Sign out</span>
              </SidebarMenuButton>
            </SidebarMenuItem>
            <SidebarMenuItem>
              <SidebarMenuButton asChild tooltip="Corresponding source">
                <a href="https://github.com/alhadebe/unsloth-creative" target="_blank" rel="noreferrer">
                  <ExternalLink className="size-4" aria-hidden="true" /><span>Source &amp; license</span>
                </a>
              </SidebarMenuButton>
            </SidebarMenuItem>
          </SidebarMenu>
          <p className="px-2 text-xs text-muted-foreground group-data-[collapsible=icon]:hidden">
            Unofficial edition. Built by the Unsloth team. Copyright 2026-Present the Unsloth team. Licensed under Apache 2.0 and the GNU AGPLv3.
          </p>
        </SidebarFooter>
      </Sidebar>
    </TooltipProvider>
  );
}
