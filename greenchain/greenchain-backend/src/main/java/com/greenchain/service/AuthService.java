package com.greenchain.service;

import com.greenchain.config.JwtUtil;
import com.greenchain.dto.LoginRequest;
import com.greenchain.dto.LoginResponse;
import com.greenchain.model.User;
import com.greenchain.repository.UserRepository;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.stereotype.Service;

import java.util.HashMap;
import java.util.Map;

@Service
public class AuthService {

    private final UserRepository userRepo;
    private final JwtUtil jwtUtil;
    private final BCryptPasswordEncoder passwordEncoder;

    public AuthService(UserRepository userRepo, JwtUtil jwtUtil) {
        this.userRepo = userRepo;
        this.jwtUtil = jwtUtil;
        this.passwordEncoder = new BCryptPasswordEncoder();
    }

    public LoginResponse login(LoginRequest req) {
        User user = userRepo.findByUsername(req.getUsername())
                .orElseThrow(() -> new RuntimeException("用户名不存在"));
        if (!passwordEncoder.matches(req.getPassword(), user.getPassword())) {
            throw new RuntimeException("密码错误");
        }
        String token = jwtUtil.generateToken(user.getId(), user.getRole());
        return LoginResponse.builder()
                .token(token)
                .role(user.getRole())
                .userId(user.getId())
                .realName(user.getRealName())
                .build();
    }

    public Map<String, String> register(String username, String password, String role, String realName) {
        if (userRepo.existsByUsername(username)) {
            throw new RuntimeException("用户名已存在");
        }
        User user = User.builder()
                .username(username)
                .password(passwordEncoder.encode(password))
                .role(role)
                .realName(realName)
                .build();
        userRepo.save(user);
        Map<String, String> resp = new HashMap<>();
        resp.put("message", "注册成功");
        return resp;
    }
}
