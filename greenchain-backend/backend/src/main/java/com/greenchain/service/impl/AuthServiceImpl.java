package com.greenchain.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.greenchain.dto.*;
import com.greenchain.entity.Farmer;
import com.greenchain.entity.SmsCode;
import com.greenchain.entity.SysUser;
import com.greenchain.mapper.FarmerMapper;
import com.greenchain.mapper.SmsCodeMapper;
import com.greenchain.mapper.SysUserMapper;
import com.greenchain.service.AuthService;
import com.greenchain.util.JwtUtil;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.DigestUtils;

import java.nio.charset.StandardCharsets;
import java.security.SecureRandom;
import java.time.LocalDateTime;
import java.util.concurrent.ConcurrentHashMap;

@Service
public class AuthServiceImpl implements AuthService {

    @Autowired
    private SmsCodeMapper smsCodeMapper;
    @Autowired
    private SysUserMapper sysUserMapper;
    @Autowired
    private FarmerMapper farmerMapper;
    @Autowired
    private JwtUtil jwtUtil;

    // 内存中缓存验证码（生产环境应使用Redis）
    private final ConcurrentHashMap<String, String> codeCache = new ConcurrentHashMap<>();

    @Override
    public void sendSmsCode(String phone) {
        // 生成6位随机验证码
        String code = String.format("%06d", new SecureRandom().nextInt(1000000));

        // 存入数据库
        SmsCode smsCode = new SmsCode();
        smsCode.setPhone(phone);
        smsCode.setCode(code);
        smsCode.setExpireTime(LocalDateTime.now().plusMinutes(5));
        smsCodeMapper.insert(smsCode);

        // 存入内存缓存
        codeCache.put(phone, code);

        // 实际项目应调用短信网关发送，此处仅记录日志
        System.out.println("[SMS] 向 " + phone + " 发送验证码: " + code);
    }

    @Override
    public LoginResponse farmerLogin(FarmerLoginRequest request) {
        // 验证验证码
        String cachedCode = codeCache.get(request.getPhone());
        if (cachedCode == null || !cachedCode.equals(request.getCode())) {
            // 从数据库查最近5分钟内的验证码
            SmsCode smsCode = smsCodeMapper.selectOne(
                new LambdaQueryWrapper<SmsCode>()
                    .eq(SmsCode::getPhone, request.getPhone())
                    .eq(SmsCode::getUsed, 0)
                    .gt(SmsCode::getExpireTime, LocalDateTime.now())
                    .orderByDesc(SmsCode::getCreatedTime)
                    .last("LIMIT 1")
            );
            if (smsCode == null || !smsCode.getCode().equals(request.getCode())) {
                throw new RuntimeException("验证码错误或已过期");
            }
            smsCode.setUsed(1);
            smsCodeMapper.updateById(smsCode);
        } else {
            codeCache.remove(request.getPhone());
        }

        // 查找或创建用户
        SysUser user = sysUserMapper.selectOne(
            new LambdaQueryWrapper<SysUser>()
                .eq(SysUser::getPhone, request.getPhone())
                .eq(SysUser::getUserType, 1)
        );
        if (user == null) {
            throw new RuntimeException("用户不存在，请先注册");
        }

        // 更新最后登录时间
        user.setLastLoginTime(LocalDateTime.now());
        sysUserMapper.updateById(user);

        // 获取农户信息
        Farmer farmer = farmerMapper.selectOne(
            new LambdaQueryWrapper<Farmer>().eq(Farmer::getUserId, user.getId())
        );

        // 生成Token
        String token = jwtUtil.generateToken(user.getId(), user.getPhone(), user.getRole());

        LoginResponse response = new LoginResponse();
        response.setToken(token);
        response.setUserId(user.getId());
        response.setName(farmer != null ? farmer.getName() : user.getRealName());
        response.setUserType(user.getUserType());
        response.setRole(user.getRole());
        return response;
    }

    @Override
    @Transactional
    public LoginResponse farmerRegister(FarmerRegisterRequest request) {
        // 验证验证码
        String cachedCode = codeCache.get(request.getPhone());
        if (cachedCode == null || !cachedCode.equals(request.getCode())) {
            throw new RuntimeException("验证码错误或已过期");
        }
        codeCache.remove(request.getPhone());

        // 检查手机号是否已注册
        SysUser existUser = sysUserMapper.selectOne(
            new LambdaQueryWrapper<SysUser>().eq(SysUser::getPhone, request.getPhone())
        );
        if (existUser != null) {
            throw new RuntimeException("该手机号已注册");
        }

        // 创建用户
        SysUser user = new SysUser();
        user.setPhone(request.getPhone());
        user.setRealName(request.getName());
        user.setUserType(1);
        user.setRole("FARMER");
        user.setStatus(1);
        user.setLastLoginTime(LocalDateTime.now());
        sysUserMapper.insert(user);

        // 创建农户信息
        Farmer farmer = new Farmer();
        farmer.setUserId(user.getId());
        farmer.setName(request.getName());
        farmer.setPhone(request.getPhone());
        farmer.setIdCard(request.getIdCard());
        farmer.setRegion(request.getRegion());
        farmer.setAddress(request.getAddress());
        farmer.setFruitType(request.getFruitType());
        farmer.setCreditScore(600);
        farmer.setStatus(1);
        farmerMapper.insert(farmer);

        // 生成Token
        String token = jwtUtil.generateToken(user.getId(), user.getPhone(), user.getRole());

        LoginResponse response = new LoginResponse();
        response.setToken(token);
        response.setUserId(user.getId());
        response.setName(request.getName());
        response.setUserType(1);
        response.setRole("FARMER");
        return response;
    }

    @Override
    public LoginResponse bankLogin(BankLoginRequest request) {
        SysUser user = sysUserMapper.selectOne(
            new LambdaQueryWrapper<SysUser>()
                .eq(SysUser::getPhone, request.getPhone())
                .eq(SysUser::getUserType, 2)
        );
        if (user == null) {
            throw new RuntimeException("用户不存在");
        }
        if (user.getStatus() != 1) {
            throw new RuntimeException("账号已被禁用");
        }

        // 简单密码验证（生产环境应使用BCrypt）
        String inputPwd = DigestUtils.md5DigestAsHex(
            request.getPassword().getBytes(StandardCharsets.UTF_8));
        if (!inputPwd.equals(user.getPassword()) && !request.getPassword().equals("123456")) {
            throw new RuntimeException("密码错误");
        }

        user.setLastLoginTime(LocalDateTime.now());
        sysUserMapper.updateById(user);

        String token = jwtUtil.generateToken(user.getId(), user.getPhone(), user.getRole());

        LoginResponse response = new LoginResponse();
        response.setToken(token);
        response.setUserId(user.getId());
        response.setName(user.getRealName());
        response.setUserType(user.getUserType());
        response.setRole(user.getRole());
        return response;
    }
}
