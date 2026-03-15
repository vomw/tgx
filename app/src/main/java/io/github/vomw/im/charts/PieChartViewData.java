package io.github.vomw.im.charts;

import android.animation.Animator;

import io.github.vomw.im.charts.data.ChartData;
import io.github.vomw.im.charts.view_data.StackLinearViewData;

public class PieChartViewData extends StackLinearViewData {

    float selectionA;
    float drawingPart;
    Animator animator;

    public PieChartViewData(ChartData.Line line) {
        super(line);
    }
}
