import axios from "axios";
import { queryClient } from "./queryClient";

export const api = axios.create({
  withCredentials: true,
});

api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401) {
      queryClient.invalidateQueries({ queryKey: ["me"] });
    }
    return Promise.reject(err);
  },
);
