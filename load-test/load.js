import http from "k6/http";
import { sleep, check } from "k6";

export const options = {
  vus: 30,
  duration: "3m",
};

export default function () {
  const response = http.get(`${__ENV.API_URL || "http://localhost"}/api/products`);
  check(response, {
    "status is 200": (r) => r.status === 200,
  });
  sleep(0.1);
}
