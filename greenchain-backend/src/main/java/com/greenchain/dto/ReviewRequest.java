package com.greenchain.dto;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class ReviewRequest {
    private Boolean approved;     // true=通过, false=拒绝
    private String rejectReason; // 拒绝原因
}
