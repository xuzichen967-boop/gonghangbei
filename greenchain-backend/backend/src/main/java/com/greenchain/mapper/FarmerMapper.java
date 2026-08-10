package com.greenchain.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.greenchain.entity.Farmer;
import org.apache.ibatis.annotations.Mapper;

@Mapper
public interface FarmerMapper extends BaseMapper<Farmer> {
}
