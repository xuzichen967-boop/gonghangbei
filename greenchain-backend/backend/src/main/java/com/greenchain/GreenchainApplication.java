package com.greenchain;

import org.mybatis.spring.annotation.MapperScan;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.scheduling.annotation.EnableAsync;

@SpringBootApplication
@MapperScan("com.greenchain.mapper")
@EnableAsync
public class GreenchainApplication {
    public static void main(String[] args) {
        SpringApplication.run(GreenchainApplication.class, args);
    }
}
