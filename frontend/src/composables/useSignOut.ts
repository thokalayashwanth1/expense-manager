import { createResource, dialog } from "frappe-ui";

export function useSignOut() {
  const logout = createResource({
    url: "logout",
    onSuccess: () => (window.location.href = "/login"),
  });

  const confirmSignOut = () =>
    dialog.confirm({
      title: "Sign out?",
      message: "You will need to log in again to continue.",
      confirmLabel: "Sign out",
      onConfirm: () => logout.submit(),
    });

  return { confirmSignOut };
}
