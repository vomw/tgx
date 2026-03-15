/*
 * This file is a part of Telegram X
 * Copyright © 2014 (tgx-android@pm.me)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program. If not, see <https://www.gnu.org/licenses/>.
 *
 * File created on 05/03/2018
 */
package io.github.vomw.im.receiver;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;

import io.github.vomw.im.Log;
import io.github.vomw.im.telegram.TdlibManager;
import io.github.vomw.im.tool.Intents;

import me.vkryl.core.StringUtils;

public class LiveLocationReceiver extends BroadcastReceiver {
  @Override
  public void onReceive (Context context, Intent intent) {
    final String action = intent.getAction();
    Log.i("onReceive LiveLocation action:%s", action);
    if (StringUtils.isEmpty(action)) {
      return;
    }
    switch (action) {
      case Intents.ACTION_LOCATION_STOP: {
        TdlibManager.instance().liveLocation().finishBroadcast();
        break;
      }
    }
  }
}
