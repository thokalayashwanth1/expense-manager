import { createResource, toast } from "frappe-ui";

type ActionOptions = {
  url: string;
  success?: string;
  auto?: boolean;
  params?: Record<string, unknown>;
  onSuccess?: (data: any) => void;
  onError?: (error: any) => void;
};

export const createAction = ({ success, onSuccess, onError, ...options }: ActionOptions) =>
  createResource({
    ...options,
    onSuccess: (data: any) => {
      if (success) toast.success(success);
      onSuccess?.(data);
    },
    onError: (error: any) =>
      onError ? onError(error) : toast.error(error.messages?.[0] || "Something went wrong"),
  });
