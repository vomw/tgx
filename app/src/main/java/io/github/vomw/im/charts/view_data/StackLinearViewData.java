package io.github.vomw.im.charts.view_data;

import android.graphics.Paint;

import io.github.vomw.im.charts.BaseChartView;
import io.github.vomw.im.charts.data.ChartData;

public class StackLinearViewData extends LineViewData {

    public StackLinearViewData(ChartData.Line line) {
        super(line);
        paint.setStyle(Paint.Style.FILL);
        if (BaseChartView.USE_LINES) {
            paint.setAntiAlias(false);
        }
    }
}
