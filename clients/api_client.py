from time import sleep
from typing import Any

from playwright.sync_api import APIRequestContext


class AppFollowApiClient:
    _APPS_PATH = "/client-api/v1/apps/"

    def __init__(self, request: APIRequestContext, base_url: str) -> None:
        self._request = request
        self._base_url = base_url

    def clear_apps(self, apps_id: int) -> None:
        for app in self._list_apps(apps_id):
            try:
                app_id = app["itemId"]
            except KeyError as error:
                raise AssertionError(
                    f"Apps API item is missing cleanup identifier {error.args[0]!r}"
                ) from error

            response = self._request.delete(
                f"{self._base_url}{self._APPS_PATH}",
                data={"appsId": apps_id, "appId": app_id, "isDowngrade": False},
            )
            if not response.ok:
                raise AssertionError(
                    f"Cannot delete workspace app: {response.status} {response.text()}"
                )

        for _ in range(10):
            if not self._list_apps(apps_id):
                return
            sleep(1)

        raise AssertionError(f"Apps collection {apps_id!r} is not empty after cleanup")

    def _list_apps(self, apps_id: int) -> list[dict[str, Any]]:
        response = self._request.get(
            f"{self._base_url}{self._APPS_PATH}",
            params={"appsId": apps_id, "isArchiveIncluded": "false"},
        )
        if not response.ok:
            raise AssertionError(
                f"Cannot list workspace apps: {response.status} {response.text()}"
            )

        payload = response.json()
        if isinstance(payload, list):
            return [app for app in payload if not app.get("isArchived", False)]
        if isinstance(payload, dict):
            for value in payload.values():
                if isinstance(value, list):
                    return [app for app in value if not app.get("isArchived", False)]
        raise AssertionError("Apps API returned an unexpected list response")
